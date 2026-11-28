import plotly.graph_objects as go
import streamlit as st

from core import (ACCENT, WARM, CHART_CONFIG, DANGER, MODE_COLORS, MODE_ORDER, REGION_COLORS, SUCCESS, WARN,
                  callout, cards, html, load_data, route_table, section, stats, style_fig)

df = load_data()

html("""
<div class="section" style="margin-top:0">
  <div class="eyebrow">Insights</div>
  <h1 class="sec-title" style="font-size:2.4rem">What the data shows</h1>
  <p class="sec-sub">All numbers on this page are computed live from the full dataset.</p>
</div>
""")

reg = route_table(df, "Region").sort_values("Avg_Days", ascending=False)
mode = route_table(df, "Ship Mode").set_index("Ship Mode").reindex(MODE_ORDER).reset_index()
states = route_table(df, "State/Province")
states = states[states["Orders"] >= 20].sort_values("Efficiency", ascending=False)
q = df.groupby("Order Quarter").agg(Orders=("Row ID", "count"), Delay=("Delay Flag", "mean")).reset_index()

spread = (reg["Avg_Days"].max() / reg["Avg_Days"].min() - 1) * 100
fastest_mode = mode.sort_values("Avg_Days").iloc[0]
stats([
    ("Regional spread", f"{spread:.1f}%", f"Slowest ({reg.iloc[0]['Region']}) vs fastest ({reg.iloc[-1]['Region']})", ACCENT),
    ("Fastest ship mode", fastest_mode["Ship Mode"], f"{fastest_mode['Avg_Days']:,.0f} avg days", SUCCESS),
    ("Best state", states.iloc[0]["State/Province"], f"Efficiency {states.iloc[0]['Efficiency']:.1f} · {int(states.iloc[0]['Orders'])} orders", WARM),
    ("Weakest state", states.iloc[-1]["State/Province"], f"Efficiency {states.iloc[-1]['Efficiency']:.1f} · {int(states.iloc[-1]['Orders'])} orders", DANGER),
])

# ── 1. Regions ───────────────────────────────────────────────────────────────
section("Finding 1", "Regions perform almost the same",
        f"Average lead time differs by only {spread:.1f}% between the slowest and fastest region, so no single region is a major bottleneck.")
fig = go.Figure(go.Bar(
    x=reg["Region"], y=reg["Avg_Days"], marker_color=[REGION_COLORS.get(r, ACCENT) for r in reg["Region"]],
    text=reg["Avg_Days"].map(lambda v: f"{v:,.0f}"), textposition="outside",
    customdata=reg[["Orders"]], hovertemplate="<b>%{x}</b><br>%{y:,.1f} avg days<br>%{customdata[0]:,} orders<extra></extra>",
))
style_fig(fig, "Average shipping days by region (axis zoomed in to show the small differences)", height=360)
fig.update_layout(hovermode="closest", showlegend=False)
fig.update_yaxes(range=[reg["Avg_Days"].min() * 0.98, reg["Avg_Days"].max() * 1.01])
st.plotly_chart(fig, use_container_width=True, config=CHART_CONFIG)

# ── 2. Ship modes ────────────────────────────────────────────────────────────
section("Finding 2", "Premium ship modes were not faster",
        "Same Day and First Class orders took slightly longer on average than Standard Class, and had higher delay rates. "
        "Paying for a faster mode did not buy faster delivery in this data.")
c1, c2 = st.columns(2)
for col, metric, title, fmt in (
    (c1, "Avg_Days", "Average shipping days", "{:,.0f}"),
    (c2, "On_Time", "On-time rate (%)", "{:.1f}%"),
):
    f = go.Figure(go.Bar(
        x=mode["Ship Mode"], y=mode[metric], marker_color=[MODE_COLORS[m] for m in mode["Ship Mode"]],
        text=mode[metric].map(fmt.format), textposition="outside",
        hovertemplate="<b>%{x}</b><br>%{y:,.1f}<extra></extra>",
    ))
    style_fig(f, title, height=340)
    f.update_layout(hovermode="closest", showlegend=False)
    lo, hi = mode[metric].min(), mode[metric].max()
    f.update_yaxes(range=[lo - (hi - lo) * 1.5, hi + (hi - lo) * 0.6])
    col.plotly_chart(f, use_container_width=True, config=CHART_CONFIG)

# ── 3. States ────────────────────────────────────────────────────────────────
section("Finding 3", "State-level differences are where the signal is",
        "Among states with at least 20 orders, the efficiency score varies much more than it does between regions. "
        "These are the routes worth investigating first.")
top = states.head(8)
bottom = states.tail(8).iloc[::-1]
c1, c2 = st.columns(2)
for col, data, title, color in ((c1, top, "Most efficient states", SUCCESS), (c2, bottom, "Least efficient states", DANGER)):
    f = go.Figure(go.Bar(
        x=data["Efficiency"], y=data["State/Province"], orientation="h", marker_color=color,
        text=data["Efficiency"].map(lambda v: f"{v:.1f}"), textposition="outside",
        customdata=data[["Orders", "Avg_Days"]],
        hovertemplate="<b>%{y}</b><br>Efficiency %{x:.2f}<br>%{customdata[0]:,} orders · %{customdata[1]:,.0f} avg days<extra></extra>",
    ))
    style_fig(f, title, height=360)
    f.update_layout(hovermode="closest", showlegend=False, margin=dict(l=8, r=40, t=56, b=8))
    f.update_yaxes(autorange="reversed")
    col.plotly_chart(f, use_container_width=True, config=CHART_CONFIG)

# ── 4. Seasonality & mix ─────────────────────────────────────────────────────
section("Finding 4", "Q4 is the busiest quarter, but not the most delayed")
q4 = q[q["Order Quarter"] == 4].iloc[0]
callout(f"<b>Q4 has the highest volume</b> ({int(q4['Orders']):,} order lines, {q4['Orders'] / len(df) * 100:.0f}% of the year), "
        f"yet its delay rate ({q4['Delay'] * 100:.1f}%) is in line with the other quarters. Holiday volume did not cause extra delays.", ACCENT)
choc = (df["Division"] == "Chocolate").mean() * 100
callout(f"<b>Chocolate dominates the business</b>: {choc:.1f}% of order lines. The top product is "
        f"{df['Product Name'].value_counts().index[0]} ({df['Product Name'].value_counts().iloc[0]:,} orders).", WARN)

# ── Recommendations ──────────────────────────────────────────────────────────
section("Recommendations", "What I would do next")
cards([
    ("1", "Fix the date pipeline", "Lead times of 2.5 to 4.5 years point to a data problem. Correct ship dates before using absolute day counts for SLAs.", DANGER),
    ("2", "Review premium ship modes", "Same Day and First Class didn't deliver faster here. Check what customers actually get before charging for them.", WARN),
    ("3", "Start with the weakest states", "Focus route reviews on the lowest-scoring states with enough volume, rather than whole regions.", ACCENT),
    ("4", "Plan Q4 capacity for volume", "Q4 handled the most orders without extra delays; keep that capacity plan in place.", SUCCESS),
])
