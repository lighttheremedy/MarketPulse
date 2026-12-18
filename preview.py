"""Generate a portable Plotly walkthrough with no remote scripts or API calls."""
from pathlib import Path
from plotly.offline import get_plotlyjs
from market import ASSETS, scenario, assess, H
from charts import chart

html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MarketPulse ? Offline walkthrough</title>
<style>
body{background:#090f19;color:#edf5ff;font:16px system-ui;margin:auto;padding:3vw;max-width:1150px}
header,nav,.strip{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header{justify-content:space-between}small{color:#efbd72;letter-spacing:2px}
button,article,section{border:1px solid #273549;background:#101824;color:inherit;border-radius:10px;padding:14px}
button{cursor:pointer;font-weight:bold;padding:10px 25px}button[aria-selected=true]{background:#47dfb0;color:#091724}
section{margin:16px 0}article{flex:1;min-width:125px}b{font-size:22px;display:block;margin-top:5px}
p,footer{color:#a5b6cd;font-size:14px}h1{letter-spacing:-1.5px}h3{margin:8px 0}
</style><script>""" + get_plotlyjs() + """</script>
<header><h1>MarketPulse</h1><small>SYNTHETIC SCENARIO �� OFFLINE</small></header>
<nav>""" + "".join(f'<button onclick="show({i})">{a} / USDT</button>' for i,a in enumerate(ASSETS)) + """</nav>
<p>Fictional perpetual markets �� 72 hours ending 08 Jan 2025 00:00 UTC �� No live quotes</p>
<main></main><div id="chart"></div>
<footer>Hourly close times in UTC. Positive settlement means longs paid shorts. A ratio above one means more long than short accounts. Open interest measures outstanding contracts in base coins. Direction uses a ��0.1% flat band. Drag to zoom and double-click to reset.</footer>
<script>const views=[];"""
for asset in ASSETS:
    data, now = scenario(asset)
    headline, detail = assess(data, now)
    window = {k:v.loc[v.index>now-72*H] for k,v in data.items()}
    fig = chart(window,asset,now,3,True)
    items = [("Close �� USDT", f"{data['Price'].Close.iloc[-1]:,.2f}"),
             ("OI �� "+asset, f"{data['Open interest'].iloc[-1,0]:,.1f}"),
             ("Settled funding", f"{data['Funding'].iloc[-1,0]:+.4f}%"),
             ("Long / short", f"{data['Long / short'].iloc[-1,0]:.3f}��")]
    cards = "".join(f"<article>{label}<b>{val}</b></article>" for label,val in items)
    html += f"views.push([\x60<div class='strip'>{cards}</div><section><small>24H MARKET STATE</small><h3>{headline}</h3>{detail}</section>\x60,{fig.to_json()}]);"
html += """function show(i){
document.querySelectorAll('nav button').forEach((b,n)=>b.setAttribute('aria-selected',n===i));
document.querySelector('main').innerHTML=views[i][0];
let f=views[i][1];Plotly.react('chart',f.data,f.layout,{responsive:true,displaylogo:false});
}show(0);</script></html>"""
Path("MarketPulse.html").write_text(html,encoding="utf-8")
