import plotly.graph_objects as go
from plotly.subplots import make_subplots
from market import H

UP, DOWN, BLUE, GOLD = "#47dfb0", "#ff7189", "#83aaff", "#efbd72"


def chart(data, asset, now, days, demo, quote="USDT"):
    titles = [f"Price | {quote}", f"Volume | {asset}", f"Open interest | {asset}",
              "Funding | % per settlement", "Long / short | account ratio"]
    fig = make_subplots(rows=5, cols=1, shared_xaxes=True, vertical_spacing=.062,
                        row_heights=[.39,.11,.18,.15,.17], subplot_titles=titles)
    if "Price" in data:
        p = data["Price"]
        fig.add_trace(go.Candlestick(x=p.index, open=p.Open, high=p.High, low=p.Low,
                      close=p.Close, increasing_line_color=UP, decreasing_line_color=DOWN,
                      name="Close"), 1, 1)
        fig.add_trace(go.Bar(x=p.index, y=p.Volume, marker_color=[
            UP if c>=o else DOWN for c,o in zip(p.Close,p.Open)], opacity=.65, name="Volume"), 2, 1)
    for row, key in enumerate(["Open interest","Funding","Long / short"], 3):
        if key not in data:
            continue
        s = data[key][key]
        if row == 4:
            trace = go.Bar(x=s.index, y=s, width=2700000, name=key,
                           marker_color=[UP if v>=0 else DOWN for v in s])
        else:
            s = s.reindex(s.index.union(s.index+H).sort_values()[:-1])
            trace = go.Scatter(x=s.index, y=s, name=key, line_color=BLUE if row==3 else GOLD)
        fig.add_trace(trace, row, 1)
        if row == 5:
            fig.add_hline(y=1, line_dash="dot", line_color="#8995aa", row=row, col=1)
    fig.update_layout(template="plotly_dark", height=920, showlegend=False,
                      margin=dict(l=5,r=16,t=42,b=35), paper_bgcolor="#101824",
                      plot_bgcolor="#101824", font_color="#c9d5e7", hovermode="x unified",
                      xaxis_rangeslider_visible=False)
    fig.update_annotations(font_size=13, x=0, xanchor="left")
    if demo:
        fig.add_annotation(x=.99, y=1, xref="paper", yref="paper", text="SYNTHETIC",
                           showarrow=False, font_color=GOLD, yanchor="bottom")
    fig.update_xaxes(range=[now-days*24*H,now+H], gridcolor="#1d293a", tickformat="%d %b %H:%M")
    fig.update_yaxes(gridcolor="#243044", side="right", automargin=True)
    return fig
