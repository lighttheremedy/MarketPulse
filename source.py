"""Read-only, bounded public transport and process-local quota control."""
import json
import sqlite3
import threading
import time
from contextlib import closing

import requests
from market import ASSETS, FEEDS, normalize
from kraken import fetch_kraken

_lock = threading.Lock()
_resume = 0
ERRORS = (ValueError, TypeError, KeyError, IndexError, OverflowError, requests.RequestException)


def fetch(asset, feed):
    global _resume
    if asset not in ASSETS:
        raise ValueError("Unknown asset")
    path, options = FEEDS[feed]
    if time.monotonic() < _resume:
        raise ValueError("Provider cooldown")
    response = requests.get("https://api.bybit.com/v5/market/" + path,
                            params=dict(category="linear", symbol=asset+"USDT", **options),
                            timeout=(3, 5), allow_redirects=False)
    if response.status_code in (403, 429):
        _resume = time.monotonic() + 600
    if response.status_code != 200:
        raise ValueError(f"HTTP {response.status_code}")
    payload = response.json()
    if payload["retCode"] in (10006, 10429):
        _resume = time.monotonic() + 600
    if payload["retCode"] != 0:
        raise ValueError(f"Provider code {payload['retCode']}")
    return payload


def load(asset, feed, now, path="pulse.sqlite", provider="bybit"):
    if provider not in ("bybit", "kraken"):
        raise ValueError("Unknown provider")
    key = provider + ":" + asset + ":" + feed
    with _lock, closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS cache(k TEXT PRIMARY KEY, ts REAL, body TEXT)")
        old = db.execute("SELECT ts,body FROM cache WHERE k=?", (key,)).fetchone()
        age = time.time()-old[0] if old else float("inf")
        cached = None
        if 0 <= age <= 3600:
            try:
                cached = normalize(feed, json.loads(old[1]), asset+"USDT", now)
            except ERRORS:
                pass
        if cached is not None and age < 300:
            return cached, f"Cached | {int(age)}s"
        try:
            payload = fetch_kraken(asset, feed) if provider=="kraken" else fetch(asset, feed)
            frame = normalize(feed, payload, asset+"USDT", now)
        except ERRORS as exc:
            reason = str(exc) if type(exc) is ValueError and str(exc).startswith(
                ("HTTP ", "Provider ")) else "Network or data error"
            if cached is not None:
                return cached, f"Fallback | {int(age//60)} min old | {reason}"
            return None, reason
        db.execute("REPLACE INTO cache VALUES (?,?,?)", (key,time.time(),json.dumps(payload)))
        return frame, "Fetched"
