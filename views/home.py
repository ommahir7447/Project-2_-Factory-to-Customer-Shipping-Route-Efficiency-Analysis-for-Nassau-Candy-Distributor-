import plotly.graph_objects as go
import streamlit as st

from core import (ACCENT, ACCENT_2, WARM, CHART_CONFIG, DANGER, LINKS, MODE_COLORS, MODE_ORDER, STATE_CODE_MAP, SUCCESS, WARN,
                  cards, html, load_data, route_table, section, stats, style_fig)

df = load_data()
sales, profit = df["Sales"].sum(), df["Gross Profit"].sum()

html(f"""
<div class="hero">
  <div class="pill"><span class="dot"></span>Data Science Internship Project · 2026</div>
  <h1>Which shipping routes <span class="grad">slow down delivery?</span></h1>
  <p class="lead">A route-efficiency analysis for Nassau Candy Distributor. It traces every order from factory to customer,
  scores each route on speed and consistency, and shows where ship modes and regions underperform.</p>
  <div class="hero-meta">
    <span><b>{len(df):,}</b> order lines</span>
    <span><b>{df['Region'].nunique()}</b> regions</span>
    <span><b>{df['State/Province'].nunique()}</b> states and provinces</span>
    <span><b>{df['City'].nunique()}</b> cities</span>
  </div>
</div>
""")

c1, c2, c3, _ = st.columns([1.4, 1.25, 1.1, 1.9])
c1.page_link("views/dashboard.py", label="Open the dashboard", icon=":material/arrow_forward:")
c2.page_link("views/insights.py", label="Read the insights", icon=":material/lightbulb:")
c3.page_link(LINKS["github"], label="Source code", icon=":material/code:")

stats([
    ("Total sales", f"${sales:,.0f}", f"{df['Units'].sum():,} units sold", ACCENT),
    ("Gross margin", f"{profit / sales * 100:.1f}%", f"${profit:,.0f} gross profit", SUCCESS),
    ("Customers", f"{df['Customer ID'].nunique():,}", "Across the US and Canada", ACCENT_2),
    ("Standard Class share", f"{(df['Ship Mode'] == 'Standard Class').mean() * 100:.0f}%", "Most common ship mode", WARN),
])

section("The challenge", "No view of route-level performance",
        "The company had raw order records but no way to see which factory-to-customer routes were slow or inconsistent, "
        "or whether paying for faster ship modes actually delivered faster.")
cards([
    ("01", "Raw, order-level data", "18 columns of transactions with no route, lead-time or efficiency measures.", DANGER),
    ("02", "Hidden bottlenecks", "Delays in a region or state were invisible without aggregating by route.", WARN),
    ("03", "Ship-mode trade-offs", "No evidence on whether premium modes justify their cost.", ACCENT),
])

section("At a glance", "Order volume by state",
        "Darker states place more orders. California, New York and Texas lead by a wide margin.")
st_tbl = route_table(df.dropna(subset=["State_Code"]), ["State/Province", "State_Code"])
fig = go.Figure(go.Choropleth(
    locations=st_tbl["State_Code"], z=st_tbl["Orders"], locationmode="USA-states",
    colorscale=[[0, "#e0f2fe"], [0.45, "#0e7490"], [1, "#4338ca"]], marker_line_color="#ffffff",
    colorbar=dict(title="Orders", thickness=10, len=0.6),
    text=st_tbl["State/Province"],
    hovertemplate="<b>%{text}</b><br>%{z:,} orders<extra></extra>",
))
fig.update_layout(geo=dict(scope="usa", bgcolor="rgba(0,0,0,0)", lakecolor="rgba(0,0,0,0)", landcolor="#eef1f6"))
style_fig(fig, height=430)
fig.update_layout(hovermode="closest")
st.plotly_chart(fig, use_container_width=True, config=CHART_CONFIG)

section("What it does", "From orders to route decisions")
cards([
    ("RE", "Route efficiency score", "A composite score that rewards fast and consistent routes, ranked in a leaderboard.", ACCENT),
    ("MAP", "Geographic view", "US maps of shipping days and efficiency by state, plus a regional bottleneck check.", ACCENT_2),
    ("SM", "Ship mode comparison", "Lead time, spread and delay rate for Same Day, First, Second and Standard Class.", WARN),
    ("DD", "State drill-down", "Pick any state to see its top cities, order timeline and order-level details.", SUCCESS),
    ("TS", "Trends & seasonality", "Monthly volume, a month-by-mode delay heatmap and rolling averages.", DANGER),
    ("PC", "Profitability", "Margins, cost per unit and cost per ship day by region, mode and division.", WARM),
])
