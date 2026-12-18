import sqlite3
import pandas as pd
import streamlit as st
from market import ASSETS, FEEDS, H, assess, scenario
from source import load
from charts import chart

st.set_page_config(page_title="MarketPulse - Perpetuals", layout="wide")
st.caption("DERIVATIVES / HOURLY")
left, right = st.columns([3, 2])
left.title("MarketPulse")
mode = right.radio("Source", ["Kraken public API", "Scenario", "Bybit public API (restricted)"], horizontal=True, key="market_source_v2")
a, b, c = st.columns([2, 2, 1])
provider = "kraken" if mode.startswith("Kraken") else "bybit"
quote = "USD" if provider=="kraken" else "USDT"
asset = a.selectbox(f"{quote} perpetual", ASSETS)
days = b.radio("Chart window", [1, 3, 7], index=1, horizontal=True, format_func=lambda d:f"{d}D")
c.button("Refresh", help="Recheck feeds. Five-minute cache applies.")
demo = mode == "Scenario"
if demo:
    st.warning("SCENARIO   /   Synthetic walkthrough | No actual market prices")
    data, now = scenario(asset)
    status = dict.fromkeys(FEEDS, "Synthetic")
else:
    now = pd.Timestamp.now(tz="UTC")
    data, status = {}, {}
    with st.spinner("Checking public feeds..."):
        for key in FEEDS:
            try:
                frame, status[key] = load(asset, key, now, provider=provider)
                if frame is not None:
                    data[key] = frame
            except sqlite3.Error:
                status[key] = "Cache unavailable"
    st.caption(f"{provider.upper()}   /   Requested {now:%Y-%m-%d %H:%M} UTC | Updates on interaction | 5 min cache")
    issues = {}
    for key, state in status.items():
        if key not in data or state.startswith("Fallback"):
            issues[key] = state
        elif now-data[key].index[-1] > (9 if key=="Funding" else 2)*H:
            issues[key] = "Delayed observations"
    if not data:
        if provider == "bybit":
            st.warning("Bybit is unavailable from this server. Select Kraken public API for market data.")
        else:
            st.warning("Kraken market data is currently unavailable. Try Refresh later or select Scenario for an offline walkthrough.")
    elif issues:
        st.warning(f"{len(issues)} of {len(FEEDS)} feeds are unavailable or delayed. Available observations are shown below.")
    if issues:
        with st.expander("Data connection details"):
            for feed, reason in issues.items():
                st.write(f"{feed}: {reason}")
            st.caption("HTTP 403 may indicate a provider IP restriction. Requests originate on the hosting server.")
    if not data:
        st.stop()

labels = [f"{asset} close | {quote}", f"Open interest | {asset}", "Settled funding", "Long / short | accounts"]
for col, key, label, fmt in zip(st.columns(4), FEEDS, labels, [",.2f", ",.1f", "+.4f", ".3f"]):
    with col.container(border=True):
        if key in data:
            series = data[key]["Close" if key=="Price" else key]
            stamp = series.index[-1]
            value = format(series.iloc[-1], fmt) + {"Funding":"%", "Long / short":"x"}.get(key,"")
            st.metric(label, value)
            st.caption(f"{stamp:%d %b %Y %H:%M} UTC | {status[key]}")
        else:
            st.metric(label, "N/A")

summary = None if any(status[k].startswith("Fallback") for k in list(FEEDS)[:3]) else assess(data, now)
with st.container(border=True):
    st.caption("24H MARKET STATE   /   " + ("SIMULATION" if demo else "ALIGNED OBSERVATIONS"))
    if summary:
        st.subheader(summary[0])
        st.caption(summary[1])
    else:
        st.write("Assessment paused | Waiting for fresh, aligned price, OI and funding.")
    st.caption("Rising OI means more contracts remain open. It does not identify which side initiated the move.")

window = {k:v.loc[v.index > now-days*24*H] for k,v in data.items()}
st.subheader(f"{asset} / {quote}   |   1H")
st.caption("Candle close times in UTC | Volume in coins | Zoom or drag to inspect")
st.plotly_chart(chart(window, asset, now, days, demo, quote), use_container_width=True, theme=None)
with st.expander("Method & observations"):
    st.write("The 24h comparison uses exact matching hourly endpoints. Changes within +/-0.1% are flat. Positive funding means longs paid shorts. Rates are per settlement. A ratio above 1 indicates more net-long accounts than net-short accounts, regardless of position size. Descriptive only.")
    for key, frame in window.items():
        st.write(key)
        table = frame.sort_index(ascending=False)
        name = key.replace(" / ", "_").replace(" ", "_")
        prefix = "synthetic" if demo else provider
        st.download_button("Download CSV", table.to_csv(), f"{prefix}_{asset}_{name}.csv", "text/csv", key=name)
        st.markdown(table.head(8).round(6).to_html(border=0, escape=True), unsafe_allow_html=True)

