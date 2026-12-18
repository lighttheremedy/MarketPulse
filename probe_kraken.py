"""One-shot candidate provider check. Public GET only, no credentials."""
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = "https://futures.kraken.com"
now = int(time.time())
since = now - 7 * 86400

def probe():
    results = []
    for symbol in ("PF_XBTUSD", "PF_ETHUSD", "PF_SOLUSD"):
        routes = {
            "price": (f"/api/charts/v1/trade/{symbol}/1h", {"from":since,"to":now}),
            "oi": (f"/api/charts/v1/analytics/{symbol}/open-interest", {"since":since,"interval":3600}),
            "ratio": (f"/api/charts/v1/analytics/{symbol}/long-short-info", {"since":since,"interval":3600}),
            "funding": ("/derivatives/api/v3/historical-funding-rates", {"symbol":symbol}),
        }
        for name,(path,params) in routes.items():
            try:
                request = Request(BASE + path + "?" + urlencode(params), headers={"Accept":"application/json","User-Agent":"MarketPulse-feasibility/0.1"})
                with urlopen(request, timeout=15) as response:
                    raw = response.read(5_000_000)
                    payload = json.loads(raw)
                print(symbol, name, "HTTP 200", "keys", list(payload))
                # Output schema and one public sample only. No private data or secrets.
                for key,val in payload.items():
                    if isinstance(val,list):
                        print(key, "count", len(val), "sample", str(val[-1:])[:600])
                    elif isinstance(val,dict):
                        print(key,"nested keys",list(val))
                        for sub,series in val.items():
                            if isinstance(series,list):
                                print(sub, "count",len(series),"sample",str(series[-1:])[:600])
                            elif isinstance(series,dict):
                                for field,samples in series.items():
                                    print(field, "count",len(samples) if isinstance(samples,list) else "", "sample",str(samples[-1:] if isinstance(samples,list) else samples)[:600])
                    else:
                        print(key, str(val)[:120])
                results.append(1)
            except HTTPError as e:
                print(symbol,name,"HTTP",e.code)
                if e.code in (403,429):
                    return
            except Exception as e:
                print(symbol,name,type(e).__name__,str(e)[:120])
            time.sleep(0.5)
    print("HTTP-success count",sum(results),"/ 12; schema and timestamps require review")

if __name__ == "__main__":
    probe()

# Run the actual dashboard adapter after the raw contract check when dependencies exist.
if __name__ == "__main__":
    import pandas as pd
    from market import FEEDS, ASSETS, normalize, assess
    from kraken import fetch_kraken
    valid = 0
    for asset in ASSETS:
        data = {}
        for feed in FEEDS:
            try:
                payload = fetch_kraken(asset,feed)
                now = pd.Timestamp.now(tz="UTC")
                frame = normalize(feed,payload,asset+"USDT",now)
                data[feed] = frame
                print("ADAPTER",asset,feed,len(frame),str(frame.index[-1]),"last",frame.iloc[-1].to_dict())
                time.sleep(.5)
            except Exception as e:
                print("ADAPTER",asset,feed,type(e).__name__,str(e)[:200])
        if len(data)==4 and assess(data,pd.Timestamp.now(tz="UTC")):
            valid += 1
            print("ALIGNED",asset,assess(data,pd.Timestamp.now(tz="UTC"))[0])
    print("ASSESSMENTS",valid,"/ 3")
    raise SystemExit(int(valid!=3))
