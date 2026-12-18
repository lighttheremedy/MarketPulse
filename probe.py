import time
import pandas as pd
from market import ASSETS, FEEDS, H, normalize, assess
from source import fetch, ERRORS


def check():
    passed = 0
    for asset in ASSETS:
        data = {}
        for feed in FEEDS:
            start = time.monotonic()
            try:
                body = fetch(asset, feed)
                now = pd.Timestamp.now(tz="UTC")
                frame = normalize(feed, body, asset+"USDT", now)
                if now-frame.index[-1] > (9 if feed=="Funding" else 2)*H or len(frame)<2:
                    raise ValueError("Stale or insufficient data")
                print(asset, feed, len(frame), frame.index[0], frame.index[-1],
                      round(time.monotonic()-start, 2), "s")
                data[feed] = frame
            except ERRORS as exc:
                print(asset, feed, type(exc).__name__, str(exc)[:100])
        if len(data)==4 and assess(data, pd.Timestamp.now(tz="UTC")):
            passed += 1
    print(f"{passed}/3 contracts passed")
    return passed == 3


if __name__ == "__main__":
    raise SystemExit(int(not check()))
