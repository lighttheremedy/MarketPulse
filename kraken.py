"""Kraken Futures public market adapter; no authentication."""
import time
import math

import pandas as pd
import requests

from market import ASSETS

BASE = "https://futures.kraken.com"
SYMBOLS = {"BTC":"PF_XBTUSD", "ETH":"PF_ETHUSD", "SOL":"PF_SOLUSD"}
_resume = 0


def transform(feed, payload, asset, now):
    """Convert documented Kraken fields to the internal normalized input shape."""
    rows = []
    symbol = asset + "USDT"  # internal validation token only; UI labels USD
    if feed == "Price":
        for c in payload["candles"]:
            rows.append([c["time"],c["open"],c["high"],c["low"],c["close"],c["volume"]])
    elif feed == "Funding":
        if payload["result"] != "success":
            raise ValueError("Provider funding error")
        for r in payload["rates"]:
            start = pd.Timestamp(r["timestamp"])
            if start.tzinfo is None:
                raise ValueError("Funding timestamp lacks timezone")
            end = start + pd.Timedelta(hours=1)
            if now-pd.Timedelta(days=8) <= end <= now:
                rows.append({"fundingRateTimestamp":int(end.timestamp()*1000),
                             "fundingRate":r["relativeFundingRate"]})
    else:
        if payload.get("errors"):
            raise ValueError("Provider analytics error")
        result = payload["result"]
        times = result["timestamp"]
        data = result["data"]
        if feed == "Open interest":
            for t, val in zip(times, data, strict=True):
                rows.append({"timestamp":(int(t)+3600)*1000, "openInterest":val[3]})
        elif feed == "Long / short":
            # The upstream 'ratio' is long share; compute actual count ratio.
            for t,a,b in zip(times,data["longCount"],data["shortCount"],strict=True):
                a,b = float(a),float(b)
                if not (math.isfinite(a) and math.isfinite(b) and a>=0 and b>0):
                    raise ValueError("Invalid long/short counts")
                rows.append({"timestamp":(int(t)+3600)*1000,
                             "buyRatio":a/(a+b),"sellRatio":b/(a+b)})
        else:
            raise ValueError("Unknown feed")
    return {"result":{"symbol":symbol,"list":rows}}


def fetch_kraken(asset, feed):
    global _resume
    if asset not in ASSETS:
        raise ValueError("Unknown asset")
    if time.monotonic() < _resume:
        raise ValueError("Provider cooldown")
    symbol = SYMBOLS[asset]
    now = pd.Timestamp.now(tz="UTC")
    end = int(now.timestamp())
    start = end-8*86400
    routes = {
        "Price":(f"/api/charts/v1/trade/{symbol}/1h",{"from":start,"to":end}),
        "Open interest":(f"/api/charts/v1/analytics/{symbol}/open-interest",{"since":start,"interval":3600}),
        "Long / short":(f"/api/charts/v1/analytics/{symbol}/long-short-info",{"since":start,"interval":3600}),
        "Funding":("/derivatives/api/v3/historical-funding-rates",{"symbol":symbol}),
    }
    path, params = routes[feed]
    response = requests.get(BASE+path, params=params, timeout=(3,8), allow_redirects=False)
    if response.status_code in (403,429):
        _resume = time.monotonic()+600
    if response.status_code != 200:
        raise ValueError(f"HTTP {response.status_code}")
    return transform(feed,response.json(),asset,now)
