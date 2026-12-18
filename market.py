"""Normalize exchange observations and describe aligned changes."""
import numpy as np
import pandas as pd

H = pd.Timedelta(hours=1)
ASSETS = ("BTC", "ETH", "SOL")
FEEDS = {
    "Price": ("kline", dict(interval="60", limit=180)),
    "Open interest": ("open-interest", dict(intervalTime="1h", limit=180)),
    "Funding": ("funding/history", dict(limit=60)),
    "Long / short": ("account-ratio", dict(period="1h", limit=180)),
}


def normalize(feed, payload, symbol, now):
    result = payload["result"]
    if result.get("symbol", symbol) != symbol:
        raise ValueError("Wrong contract")
    rows = []
    for r in result["list"]:
        if feed == "Price":
            t, o, h, l, c, v = r[:6]
            values = dict(zip(("Open", "High", "Low", "Close", "Volume"),
                              map(float, (o, h, l, c, v))))
            if not (0 < float(l) <= min(float(o), float(c)) <=
                    max(float(o), float(c)) <= float(h) and float(v) >= 0):
                raise ValueError("Invalid candle")
        else:
            if r.get("symbol", symbol) != symbol:
                raise ValueError("Wrong symbol")
            if feed == "Funding":
                t = r["fundingRateTimestamp"]
                values = {"Funding": float(r["fundingRate"]) * 100}
            elif feed == "Open interest":
                t = r["timestamp"]
                values = {feed: float(r["openInterest"])}
                if values[feed] <= 0:
                    raise ValueError("Invalid OI")
            else:
                t = r["timestamp"]
                a, b = float(r["buyRatio"]), float(r["sellRatio"])
                if not (0 <= a <= 1 and 0 < b <= 1 and abs(a+b-1) < .002):
                    raise ValueError("Invalid holder shares")
                values = {feed: a / b}
        stamp = pd.to_datetime(int(t), unit="ms", utc=True, errors="coerce")
        if pd.isna(stamp):
            raise ValueError("Invalid timestamp")
        if feed == "Price":
            stamp += H
        if stamp <= now:
            rows.append({"UTC": stamp, **values})
    if not rows:
        raise ValueError("No completed observations")
    frame = pd.DataFrame(rows).set_index("UTC").sort_index()
    if frame.index.has_duplicates or not np.isfinite(frame.values).all():
        raise ValueError("Duplicate or nonfinite data")
    return frame


def assess(data, now):
    if not {"Price", "Open interest", "Funding"} <= data.keys():
        return None
    pair = data["Price"][["Close"]].join(data["Open interest"], how="inner").loc[:now]
    if pair.empty:
        return None
    end = pair.index[-1]
    start = end - 24*H
    funding = data["Funding"].loc[:end]
    if (now-end > 2*H or start not in pair.index or funding.empty
            or end-funding.index[-1] > 9*H):
        return None
    price, oi = (pair.loc[end] / pair.loc[start] - 1) * 100
    rate = funding.iloc[-1, 0]
    def direction(x):
        return "up" if x > .1 else "down" if x < -.1 else "flat"
    payer = "Longs paid" if rate > 0 else "Shorts paid" if rate < 0 else "Zero funding"
    return (f"Price {direction(price)} ({price:+.2f}%) �� OI {direction(oi)} ({oi:+.2f}%)"
            f" �� {payer} ({rate:+.4f}%)",
            f"24h ending {end:%d %b %Y %H:%M} UTC �� Settlement {funding.index[-1]:%d %b %H:%M} UTC")


def scenario(asset):
    """Explicitly fictional offline walkthrough. Never used as exchange fallback."""
    i = ASSETS.index(asset)
    rng = np.random.default_rng(101+i)
    t = pd.date_range(end="2025-01-08", periods=180, freq="h", tz="UTC", name="UTC")
    p = [90000, 3200, 180][i] * np.exp(rng.normal(.0004, .006, 181).cumsum())
    c, o = p[1:], p[:-1]
    return {
        "Price": pd.DataFrame(dict(Open=o, Close=c, High=np.maximum(o,c)*1.003,
                                   Low=np.minimum(o,c)*.997, Volume=rng.gamma(4, 90, len(t))), index=t),
        "Open interest": pd.DataFrame({"Open interest": 45000+rng.normal(0,250,len(t)).cumsum()}, index=t),
        "Funding": pd.DataFrame({"Funding": rng.normal(.004,.008,len(t[7::8]))}, index=t[7::8]),
        "Long / short": pd.DataFrame({"Long / short": 1+rng.normal(0,.009,len(t)).cumsum()}, index=t),
    }, t[-1]
