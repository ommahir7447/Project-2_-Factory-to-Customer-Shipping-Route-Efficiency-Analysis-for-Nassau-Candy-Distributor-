import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from core import CHART_CONFIG, callout, html, load_data, panel_title, stats, style_fig

TEAL, AMBER, CORAL, PURPLE, CYAN = "#0e7490", "#818cf8", "#db2777", "#4338ca", "#06b6d4"
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#4b5568"),
    margin=dict(l=8, r=8, t=56, b=8),
    hoverlabel=dict(bgcolor="#ffffff", bordercolor="#e3e7ef", font=dict(family="Inter", size=12, color="#14213d")),
)


def apply_layout(fig, title="", height=420, **kwargs):
    style_fig(fig, title, height)
    fig.update_layout(hovermode="closest", **kwargs)
    return fig


df_raw = load_data()

# ── Filters (sidebar) ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Filters")
    min_date, max_date = df_raw["Order Date"].min().date(), df_raw["Order Date"].max().date()
    date_range = st.date_input("Order date", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    all_regions = sorted(df_raw["Region"].unique())
    selected_regions = st.multiselect("Region", all_regions, default=all_regions)
    states_in_regions = sorted(df_raw[df_raw["Region"].isin(selected_regions)]["State/Province"].unique())
    selected_states = st.multiselect("State / Province", states_in_regions, default=[],
                                     placeholder="All states in the selected regions")
    selected_modes = st.multiselect("Ship mode", sorted(df_raw["Ship Mode"].unique()), default=sorted(df_raw["Ship Mode"].unique()))
    selected_divisions = st.multiselect("Division", sorted(df_raw["Division"].unique()), default=sorted(df_raw["Division"].unique()))
    lo, hi = int(df_raw["Shipping Days"].min()), int(df_raw["Shipping Days"].max())
    lead_time_range = st.slider("Shipping days", min_value=lo, max_value=hi, value=(lo, hi))

mask = (
    df_raw["Region"].isin(selected_regions)
    & df_raw["State/Province"].isin(selected_states or states_in_regions)
    & df_raw["Ship Mode"].isin(selected_modes)
    & df_raw["Division"].isin(selected_divisions)
    & df_raw["Shipping Days"].between(*lead_time_range)
)
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    mask &= df_raw["Order Date"].dt.date.between(date_range[0], date_range[1])
df = df_raw[mask].copy()

html(f"""
<div style="display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:1rem;margin-bottom:.5rem">
  <div><div class="eyebrow">Interactive dashboard</div>
  <h1 class="sec-title" style="font-size:2.1rem;margin:0">Shipping route performance</h1></div>
  <div class="muted" style="font-size:.85rem">{len(df):,} of {len(df_raw):,} order lines · use the sidebar to filter</div>
</div>
""")

if df.empty:
    callout("No orders match the current filters. Widen the filters in the sidebar.", CORAL)
    st.stop()

stats([
    ("Order lines", f"{len(df):,}", f"{df['Customer ID'].nunique():,} customers", TEAL),
    ("Avg shipping days", f"{df['Shipping Days'].mean():,.0f}", f"Median {df['Shipping Days'].median():,.0f}", AMBER),
    ("Avg efficiency score", f"{df['Route Efficiency Score'].mean():.2f}", "Higher is better", PURPLE),
    ("On-time rate", f"{(df['Delay Status'] == 'On-Time').mean() * 100:.1f}%", "Orders under the delay threshold", CORAL),
    ("Sales", f"${df['Sales'].sum():,.0f}", f"{df['Gross Profit'].sum() / df['Sales'].sum() * 100:.1f}% gross margin", CYAN),
])

SECTIONS = ["Route efficiency", "Geographic map", "Ship modes", "State drill-down", "Trends", "Profitability"]
# Only the chosen section is built and sent to the browser, which keeps each page load light.
section = st.segmented_control("Section", SECTIONS, default=SECTIONS[0], key="section",
                               label_visibility="collapsed") or SECTIONS[0]

# Distribution charts (box, violin, scatter) look the same with a random sample, at a fraction of the payload.
plot_df = df.sample(min(len(df), 2500), random_state=7) if len(df) > 2500 else df

if section == "Route efficiency":
    st.markdown('<div class="panel-title">Average Lead Time by Route</div>', unsafe_allow_html=True)

    route_stats = (
        df.groupby("Route_Region_State")
        .agg(
            Avg_Shipping_Days=("Shipping Days", "mean"),
            Avg_Efficiency=("Route Efficiency Score", "mean"),
            Orders=("Row ID", "count"),
            On_Time_Pct=("Delay Flag", lambda x: (1 - x.mean()) * 100),
        )
        .reset_index()
        .sort_values("Avg_Shipping_Days", ascending=False)
    )

    top_routes = route_stats.head(20)

    fig_lead = px.bar(
        top_routes,
        x="Avg_Shipping_Days",
        y="Route_Region_State",
        orientation="h",
        color="Avg_Shipping_Days",
        color_continuous_scale=[[0, TEAL], [0.5, AMBER], [1, CORAL]],
        custom_data=["Orders", "Avg_Efficiency", "On_Time_Pct"],
    )
    fig_lead.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Avg Shipping Days: <b>%{x:.0f}</b><br>"
            "Orders: <b>%{customdata[0]:,}</b><br>"
            "Efficiency Score: <b>%{customdata[1]:.2f}</b><br>"
            "On-Time: <b>%{customdata[2]:.1f}%</b>"
            "<extra></extra>"
        )
    )
    apply_layout(fig_lead, title="Top 20 Routes by Average Lead Time", height=580,
                 coloraxis_colorbar=dict(title="Days", thickness=12))
    fig_lead.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(fig_lead, width="stretch", config=CHART_CONFIG)

    # ── Leaderboard ──
    st.markdown('<div class="panel-title">Route Performance Leaderboard</div>', unsafe_allow_html=True)

    leaderboard = route_stats.sort_values("Avg_Efficiency", ascending=False).reset_index(drop=True)
    leaderboard.index += 1
    leaderboard.columns = ["Route", "Avg Shipping Days", "Avg Efficiency Score", "Orders", "On-Time %"]
    leaderboard["Avg Shipping Days"] = leaderboard["Avg Shipping Days"].round(0).astype(int)
    leaderboard["Avg Efficiency Score"] = leaderboard["Avg Efficiency Score"].round(2)
    leaderboard["On-Time %"] = leaderboard["On-Time %"].round(1)

    def color_efficiency(val):
        if val >= 22:
            return "background: linear-gradient(90deg, rgba(14,116,144,0.18), transparent); color: #0e7490;"
        elif val >= 19:
            return "background: linear-gradient(90deg, rgba(67,56,202,0.14), transparent); color: #4338ca;"
        else:
            return "background: linear-gradient(90deg, rgba(219,39,119,0.14), transparent); color: #db2777;"

    styled_lb = leaderboard.style.map(color_efficiency, subset=["Avg Efficiency Score"])
    st.dataframe(styled_lb, width="stretch", height=420)

# ══════════════════════════════════════════════
# TAB 2 — GEOGRAPHIC SHIPPING MAP
# ══════════════════════════════════════════════
if section == "Geographic map":
    us_df = df.dropna(subset=["State_Code"])

    state_geo = (
        us_df.groupby(["State/Province", "State_Code"])
        .agg(
            Avg_Shipping_Days=("Shipping Days", "mean"),
            Avg_Efficiency=("Route Efficiency Score", "mean"),
            Orders=("Row ID", "count"),
            On_Time_Pct=("Delay Flag", lambda x: (1 - x.mean()) * 100),
        )
        .reset_index()
    )

    st.markdown('<div class="panel-title">Shipping Lead-Time by State</div>', unsafe_allow_html=True)

    map_col1, map_col2 = st.columns(2)

    with map_col1:
        fig_map1 = go.Figure(
            go.Choropleth(
                locations=state_geo["State_Code"],
                z=state_geo["Avg_Shipping_Days"],
                locationmode="USA-states",
                colorscale=[[0, "#0e7490"], [0.35, "#a5b4fc"], [0.65, "#f472b6"], [1, "#db2777"]],
                colorbar=dict(title="Avg Days", thickness=12, len=0.6),
                text=state_geo["State/Province"],
                customdata=state_geo[["Orders", "Avg_Efficiency", "On_Time_Pct"]].values,
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "Avg Shipping Days: <b>%{z:.0f}</b><br>"
                    "Orders: <b>%{customdata[0]:,}</b><br>"
                    "Efficiency: <b>%{customdata[1]:.2f}</b><br>"
                    "On-Time: <b>%{customdata[2]:.1f}%</b>"
                    "<extra></extra>"
                ),
            )
        )
        fig_map1.update_layout(
            title_text="Average Shipping Days",
            geo=dict(
                scope="usa",
                bgcolor="rgba(0,0,0,0)",
                lakecolor="rgba(0,0,0,0)",
                landcolor="#eef1f6",
                showlakes=True,
            ),
            **PLOTLY_LAYOUT,
            height=460,
        )
        st.plotly_chart(fig_map1, width="stretch", config=CHART_CONFIG)

    with map_col2:
        fig_map2 = go.Figure(
            go.Choropleth(
                locations=state_geo["State_Code"],
                z=state_geo["Avg_Efficiency"],
                locationmode="USA-states",
                colorscale=[[0, "#db2777"], [0.35, "#f472b6"], [0.65, "#a5b4fc"], [1, "#0e7490"]],
                colorbar=dict(title="Score", thickness=12, len=0.6),
                text=state_geo["State/Province"],
                customdata=state_geo[["Orders", "Avg_Shipping_Days", "On_Time_Pct"]].values,
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "Efficiency Score: <b>%{z:.2f}</b><br>"
                    "Orders: <b>%{customdata[0]:,}</b><br>"
                    "Avg Days: <b>%{customdata[1]:.0f}</b><br>"
                    "On-Time: <b>%{customdata[2]:.1f}%</b>"
                    "<extra></extra>"
                ),
            )
        )
        fig_map2.update_layout(
            title_text="Route Efficiency Score",
            geo=dict(
                scope="usa",
                bgcolor="rgba(0,0,0,0)",
                lakecolor="rgba(0,0,0,0)",
                landcolor="#eef1f6",
                showlakes=True,
            ),
            **PLOTLY_LAYOUT,
            height=460,
        )
        st.plotly_chart(fig_map2, width="stretch", config=CHART_CONFIG)

    # ── Regional Bottleneck ──
    st.markdown('<div class="panel-title">Regional Bottleneck Analysis</div>', unsafe_allow_html=True)

    region_stats = (
        df.groupby("Region")
        .agg(
            Avg_Shipping_Days=("Shipping Days", "mean"),
            Avg_Efficiency=("Route Efficiency Score", "mean"),
            Orders=("Row ID", "count"),
            Delayed=("Delay Flag", "sum"),
        )
        .reset_index()
        .sort_values("Avg_Shipping_Days", ascending=False)
    )
    region_stats["Delay_Rate"] = (region_stats["Delayed"] / region_stats["Orders"] * 100).round(1)

    bn_col1, bn_col2 = st.columns(2)

    with bn_col1:
        fig_bn = px.bar(
            region_stats,
            x="Region",
            y="Avg_Shipping_Days",
            color="Avg_Shipping_Days",
            color_continuous_scale=[[0, TEAL], [0.5, AMBER], [1, CORAL]],
            text="Avg_Shipping_Days",
            custom_data=["Orders", "Delay_Rate"],
        )
        fig_bn.update_traces(
            texttemplate="%{text:.0f}",
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Avg Days: <b>%{y:.0f}</b><br>"
                "Orders: <b>%{customdata[0]:,}</b><br>"
                "Delay Rate: <b>%{customdata[1]:.1f}%</b>"
                "<extra></extra>"
            ),
        )
        apply_layout(fig_bn, title="Avg Shipping Days by Region", height=400,
                     showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig_bn, width="stretch", config=CHART_CONFIG)

    with bn_col2:
        fig_dr = px.bar(
            region_stats,
            x="Region",
            y="Delay_Rate",
            color="Delay_Rate",
            color_continuous_scale=[[0, TEAL], [0.5, AMBER], [1, CORAL]],
            text="Delay_Rate",
            custom_data=["Orders", "Avg_Shipping_Days"],
        )
        fig_dr.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Delay Rate: <b>%{y:.1f}%</b><br>"
                "Orders: <b>%{customdata[0]:,}</b><br>"
                "Avg Days: <b>%{customdata[1]:.0f}</b>"
                "<extra></extra>"
            ),
        )
        apply_layout(fig_dr, title="Delay Rate (%) by Region", height=400,
                     showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig_dr, width="stretch", config=CHART_CONFIG)


# ══════════════════════════════════════════════
# TAB 3 — SHIP MODE COMPARISON
# ══════════════════════════════════════════════
if section == "Ship modes":
    st.markdown('<div class="panel-title">Lead Time Comparison by Ship Mode</div>', unsafe_allow_html=True)

    mode_stats = (
        df.groupby("Ship Mode")
        .agg(
            Avg_Days=("Shipping Days", "mean"),
            Median_Days=("Shipping Days", "median"),
            Avg_Efficiency=("Route Efficiency Score", "mean"),
            Orders=("Row ID", "count"),
            Delayed=("Delay Flag", "sum"),
        )
        .reset_index()
    )
    mode_stats["On_Time_Pct"] = ((1 - mode_stats["Delayed"] / mode_stats["Orders"]) * 100).round(1)

    # ── KPI row per mode ──
    mode_order = ["Same Day", "First Class", "Second Class", "Standard Class"]
    mode_colors = {"Same Day": PURPLE, "First Class": TEAL, "Second Class": AMBER, "Standard Class": CORAL}

    mode_cols = st.columns(len(mode_order))
    for i, mode in enumerate(mode_order):
        row = mode_stats[mode_stats["Ship Mode"] == mode]
        if row.empty:
            continue
        row = row.iloc[0]
        with mode_cols[i]:
            st.metric(mode, f"{row['Avg_Days']:.0f} days",
                      delta=f"{row['On_Time_Pct']:.0f}% on-time")

    sm_col1, sm_col2 = st.columns(2)

    with sm_col1:
        # ── Grouped bar ──
        fig_mode_bar = px.bar(
            mode_stats.sort_values("Avg_Days"),
            x="Ship Mode",
            y="Avg_Days",
            color="Ship Mode",
            color_discrete_sequence=[TEAL, CYAN, AMBER, CORAL],
            text="Avg_Days",
            custom_data=["Orders", "On_Time_Pct"],
        )
        fig_mode_bar.update_traces(
            texttemplate="%{text:.0f}",
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Avg Days: <b>%{y:.0f}</b><br>"
                "Orders: <b>%{customdata[0]:,}</b><br>"
                "On-Time: <b>%{customdata[1]:.1f}%</b>"
                "<extra></extra>"
            ),
        )
        apply_layout(fig_mode_bar, title="Average Shipping Days by Mode", height=440, showlegend=False)
        st.plotly_chart(fig_mode_bar, width="stretch", config=CHART_CONFIG)

    with sm_col2:
        # ── Box plot ──
        fig_box = px.box(
            plot_df,
            x="Ship Mode",
            y="Shipping Days",
            color="Ship Mode",
            color_discrete_sequence=[TEAL, CYAN, AMBER, CORAL],
            category_orders={"Ship Mode": mode_order},
        )
        fig_box.update_traces(
            hovertemplate="<b>%{x}</b><br>Shipping Days: %{y}<extra></extra>"
        )
        apply_layout(fig_box, title="Shipping Days Distribution by Mode", height=440, showlegend=False)
        st.plotly_chart(fig_box, width="stretch", config=CHART_CONFIG)

    # ── Donut: delay rate per ship mode ──
    st.markdown('<div class="panel-title">Delay Breakdown by Ship Mode</div>', unsafe_allow_html=True)

    donut_col1, donut_col2 = st.columns([1, 1])

    with donut_col1:
        delay_by_mode = df.groupby(["Ship Mode", "Delay Status"]).size().reset_index(name="Count")
        fig_donut = px.sunburst(
            delay_by_mode,
            path=["Ship Mode", "Delay Status"],
            values="Count",
            color="Delay Status",
            color_discrete_map={"On-Time": TEAL, "Delayed": CORAL},
        )
        apply_layout(fig_donut, title="Order Distribution: Ship Mode to Delay Status", height=440)
        st.plotly_chart(fig_donut, width="stretch", config=CHART_CONFIG)

    with donut_col2:
        # ── Summary table ──
        summary_tbl = mode_stats[["Ship Mode", "Orders", "Avg_Days", "Median_Days", "Avg_Efficiency", "On_Time_Pct"]].copy()
        summary_tbl.columns = ["Ship Mode", "Orders", "Avg Days", "Median Days", "Avg Efficiency", "On-Time %"]
        summary_tbl["Avg Days"] = summary_tbl["Avg Days"].round(0).astype(int)
        summary_tbl["Median Days"] = summary_tbl["Median Days"].round(0).astype(int)
        summary_tbl["Avg Efficiency"] = summary_tbl["Avg Efficiency"].round(2)
        summary_tbl = summary_tbl.set_index("Ship Mode")
        panel_title("Ship mode summary")
        st.dataframe(summary_tbl, width="stretch", height=360)


# ══════════════════════════════════════════════
# TAB 4 — ROUTE DRILL-DOWN
# ══════════════════════════════════════════════
if section == "State drill-down":
    st.markdown('<div class="panel-title">State-Level Performance Insights</div>', unsafe_allow_html=True)

    available_states = sorted(df["State/Province"].unique())
    selected_state = st.selectbox("Select a State / Province", available_states, key="drill_state")

    state_df = df[df["State/Province"] == selected_state].copy()


    # ── State KPIs ──
    s_orders = len(state_df)
    s_avg_days = state_df["Shipping Days"].mean()
    s_avg_eff = state_df["Route Efficiency Score"].mean()
    s_ontime = (state_df["Delay Status"] == "On-Time").mean() * 100
    s_avg_profit = state_df["Profit Margin (%)"].mean()
    s_cities = state_df["City"].nunique()

    sk1, sk2, sk3, sk4, sk5, sk6 = st.columns(6)
    sk1.metric("Orders", f"{s_orders:,}")
    sk2.metric("Avg Ship Days", f"{s_avg_days:.0f}")
    sk3.metric("Efficiency Score", f"{s_avg_eff:.2f}")
    sk4.metric("On-Time Rate", f"{s_ontime:.1f}%")
    sk5.metric("Avg Profit Margin", f"{s_avg_profit:.1f}%")
    sk6.metric("Cities Served", f"{s_cities}")

    drill_col1, drill_col2 = st.columns(2)

    with drill_col1:
        # ── Top cities ──
        city_stats = (
            state_df.groupby("City")
            .agg(
                Orders=("Row ID", "count"),
                Avg_Days=("Shipping Days", "mean"),
                Avg_Efficiency=("Route Efficiency Score", "mean"),
            )
            .reset_index()
            .sort_values("Orders", ascending=False)
            .head(15)
        )

        fig_city = px.bar(
            city_stats,
            x="City",
            y="Orders",
            color="Avg_Days",
            color_continuous_scale=[[0, TEAL], [0.5, AMBER], [1, CORAL]],
            custom_data=["Avg_Days", "Avg_Efficiency"],
        )
        fig_city.update_traces(
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Orders: <b>%{y}</b><br>"
                "Avg Days: <b>%{customdata[0]:.0f}</b><br>"
                "Efficiency: <b>%{customdata[1]:.2f}</b>"
                "<extra></extra>"
            )
        )
        apply_layout(fig_city, title=f"Top Cities in {selected_state}", height=420,
                     coloraxis_colorbar=dict(title="Avg Days", thickness=10))
        fig_city.update_xaxes(tickangle=45)
        st.plotly_chart(fig_city, width="stretch", config=CHART_CONFIG)

    with drill_col2:
        # ── Timeline scatter ──
        fig_timeline = px.scatter(
            state_df,
            x="Order Date",
            y="Shipping Days",
            color="Delay Status",
            color_discrete_map={"On-Time": TEAL, "Delayed": CORAL},
            opacity=0.7,
            custom_data=["Order ID", "City", "Ship Mode", "Route Efficiency Score"],
        )
        fig_timeline.update_traces(
            marker=dict(size=7, line=dict(width=0.5, color="#ffffff")),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "City: %{customdata[1]}<br>"
                "Mode: %{customdata[2]}<br>"
                "Date: %{x|%b %d, %Y}<br>"
                "Days: <b>%{y}</b><br>"
                "Efficiency: %{customdata[3]:.2f}"
                "<extra></extra>"
            ),
        )
        apply_layout(fig_timeline, title=f"Shipment Timeline \u2014 {selected_state}", height=420)
        st.plotly_chart(fig_timeline, width="stretch", config=CHART_CONFIG)

    # ── Detailed data table ──
    st.markdown('<div class="panel-title">Order-Level Shipment Details</div>', unsafe_allow_html=True)

    display_cols = [
        "Order ID", "Order Date", "Ship Date", "Ship Mode", "City",
        "Division", "Product Name", "Shipping Days", "Route Efficiency Score",
        "Delay Status", "Profit Margin (%)", "Sales", "Units",
    ]
    detail_df = state_df[display_cols].sort_values("Order Date", ascending=False).reset_index(drop=True)
    detail_df["Order Date"] = detail_df["Order Date"].dt.strftime("%b %d, %Y")
    detail_df["Ship Date"] = detail_df["Ship Date"].dt.strftime("%b %d, %Y")

    st.dataframe(
        detail_df,
        width="stretch",
        height=450,
        column_config={
            "Sales": st.column_config.NumberColumn("Sales ($)", format="$%.2f"),
            "Profit Margin (%)": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
            "Route Efficiency Score": st.column_config.ProgressColumn(
                "Efficiency",
                min_value=0,
                max_value=float(df_raw["Route Efficiency Score"].max()),
                format="%.2f",
            ),
        },
    )

# ══════════════════════════════════════════════
# TAB 5 — TREND & SEASONALITY ANALYSIS
# ══════════════════════════════════════════════
if section == "Trends":
    st.markdown('<div class="panel-title">Monthly Shipping Volume Trend</div>', unsafe_allow_html=True)

    # ── Monthly volume line chart ──
    monthly_vol = (
        df.groupby([df["Order Date"].dt.to_period("M")])
        .agg(Orders=("Row ID", "count"), Avg_Days=("Shipping Days", "mean"))
        .reset_index()
    )
    monthly_vol["Order Date"] = monthly_vol["Order Date"].astype(str)

    fig_vol = make_subplots(specs=[[{"secondary_y": True}]])
    fig_vol.add_trace(
        go.Bar(
            x=monthly_vol["Order Date"],
            y=monthly_vol["Orders"],
            name="Orders",
            marker_color=TEAL,
            opacity=0.7,
            hovertemplate="<b>%{x}</b><br>Orders: <b>%{y:,}</b><extra></extra>",
        ),
        secondary_y=False,
    )
    fig_vol.add_trace(
        go.Scatter(
            x=monthly_vol["Order Date"],
            y=monthly_vol["Avg_Days"],
            name="Avg Shipping Days",
            mode="lines+markers",
            line=dict(color=CORAL, width=2.5),
            marker=dict(size=6),
            hovertemplate="<b>%{x}</b><br>Avg Days: <b>%{y:.0f}</b><extra></extra>",
        ),
        secondary_y=True,
    )
    apply_layout(fig_vol, title="Monthly Order Volume & Average Lead Time", height=440)
    fig_vol.update_yaxes(title_text="Orders", secondary_y=False)
    fig_vol.update_yaxes(title_text="Avg Shipping Days", secondary_y=True)
    st.plotly_chart(fig_vol, width="stretch", config=CHART_CONFIG)

    trend_col1, trend_col2 = st.columns(2)

    with trend_col1:
        # ── Seasonal delay heatmap ──
        st.markdown('<div class="panel-title">Seasonal Delay Heatmap</div>', unsafe_allow_html=True)

        heat_data = df.copy()
        heat_data["Month"] = heat_data["Order Date"].dt.month_name().str[:3]
        heat_data["Month_Num"] = heat_data["Order Date"].dt.month
        month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        heatmap_df = (
            heat_data.groupby(["Ship Mode", "Month", "Month_Num"])
            .agg(Delay_Rate=("Delay Flag", "mean"))
            .reset_index()
            .sort_values("Month_Num")
        )
        heatmap_df["Delay_Rate"] = (heatmap_df["Delay_Rate"] * 100).round(1)

        heatmap_pivot = heatmap_df.pivot(index="Ship Mode", columns="Month", values="Delay_Rate")
        heatmap_pivot = heatmap_pivot.reindex(columns=month_order)

        fig_heat = go.Figure(
            go.Heatmap(
                z=heatmap_pivot.values,
                x=heatmap_pivot.columns.tolist(),
                y=heatmap_pivot.index.tolist(),
                colorscale=[[0, "#0e7490"], [0.4, "#a5b4fc"], [1, "#db2777"]],
                colorbar=dict(title="Delay %", thickness=10),
                text=heatmap_pivot.values,
                texttemplate="%{text:.0f}%",
                textfont=dict(size=10),
                hovertemplate="<b>%{y}</b> — %{x}<br>Delay Rate: <b>%{z:.1f}%</b><extra></extra>",
            )
        )
        apply_layout(fig_heat, title="Delay Rate: Ship Mode × Month", height=380)
        st.plotly_chart(fig_heat, width="stretch", config=CHART_CONFIG)

    with trend_col2:
        # ── Quarter-over-quarter efficiency ──
        st.markdown('<div class="panel-title">Quarterly Efficiency Comparison</div>', unsafe_allow_html=True)

        q_stats = (
            df.groupby(["Order Year", "Order Quarter"])
            .agg(
                Avg_Efficiency=("Route Efficiency Score", "mean"),
                Orders=("Row ID", "count"),
                On_Time_Pct=("Delay Flag", lambda x: (1 - x.mean()) * 100),
            )
            .reset_index()
        )
        q_stats["Quarter_Label"] = q_stats["Order Year"].astype(str) + " Q" + q_stats["Order Quarter"].astype(str)

        fig_qoq = px.bar(
            q_stats,
            x="Quarter_Label",
            y="Avg_Efficiency",
            color="Avg_Efficiency",
            color_continuous_scale=[[0, CORAL], [0.5, AMBER], [1, TEAL]],
            text="Avg_Efficiency",
            custom_data=["Orders", "On_Time_Pct"],
        )
        fig_qoq.update_traces(
            texttemplate="%{text:.1f}",
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Efficiency: <b>%{y:.2f}</b><br>"
                "Orders: <b>%{customdata[0]:,}</b><br>"
                "On-Time: <b>%{customdata[1]:.1f}%</b>"
                "<extra></extra>"
            ),
        )
        apply_layout(fig_qoq, title="Avg Efficiency Score by Quarter", height=380,
                     showlegend=False, coloraxis_showscale=False)
        fig_qoq.update_xaxes(tickangle=45)
        st.plotly_chart(fig_qoq, width="stretch", config=CHART_CONFIG)

    # ── Rolling average lead-time trend ──
    st.markdown('<div class="panel-title">Rolling 30-Day Average Lead Time</div>', unsafe_allow_html=True)

    daily_avg = (
        df.groupby(df["Order Date"].dt.date)
        .agg(Avg_Days=("Shipping Days", "mean"), Orders=("Row ID", "count"))
        .reset_index()
        .sort_values("Order Date")
    )
    daily_avg["Rolling_30"] = daily_avg["Avg_Days"].rolling(window=30, min_periods=5).mean()
    daily_avg["Rolling_90"] = daily_avg["Avg_Days"].rolling(window=90, min_periods=10).mean()

    fig_roll = go.Figure()
    fig_roll.add_trace(
        go.Scatter(
            x=daily_avg["Order Date"],
            y=daily_avg["Avg_Days"],
            mode="markers",
            name="Daily Avg",
            marker=dict(color=TEAL, size=4, opacity=0.3),
            hovertemplate="Date: %{x}<br>Avg Days: %{y:.0f}<extra></extra>",
        )
    )
    fig_roll.add_trace(
        go.Scatter(
            x=daily_avg["Order Date"],
            y=daily_avg["Rolling_30"],
            mode="lines",
            name="30-Day Rolling Avg",
            line=dict(color=AMBER, width=2.5),
            hovertemplate="Date: %{x}<br>30-Day Avg: %{y:.0f}<extra></extra>",
        )
    )
    fig_roll.add_trace(
        go.Scatter(
            x=daily_avg["Order Date"],
            y=daily_avg["Rolling_90"],
            mode="lines",
            name="90-Day Rolling Avg",
            line=dict(color=PURPLE, width=2, dash="dash"),
            hovertemplate="Date: %{x}<br>90-Day Avg: %{y:.0f}<extra></extra>",
        )
    )
    apply_layout(fig_roll, title="Daily Lead Time with Rolling Averages", height=400)
    st.plotly_chart(fig_roll, width="stretch", config=CHART_CONFIG)


# ══════════════════════════════════════════════
# TAB 6 — PROFITABILITY & COST ANALYTICS
# ══════════════════════════════════════════════
if section == "Profitability":
    st.markdown('<div class="panel-title">Profit Margin Analysis</div>', unsafe_allow_html=True)

    prof_col1, prof_col2 = st.columns(2)

    with prof_col1:
        # ── Profit margin by region (violin) ──
        fig_viol_r = px.violin(
            plot_df,
            x="Region",
            y="Profit Margin (%)",
            color="Region",
            color_discrete_sequence=[TEAL, AMBER, PURPLE, CORAL, CYAN],
            box=True,
            points="outliers",
        )
        fig_viol_r.update_traces(
            hovertemplate="<b>%{x}</b><br>Margin: %{y:.1f}%<extra></extra>"
        )
        apply_layout(fig_viol_r, title="Profit Margin Distribution by Region", height=440, showlegend=False)
        st.plotly_chart(fig_viol_r, width="stretch", config=CHART_CONFIG)

    with prof_col2:
        # ── Profit margin by ship mode (violin) ──
        fig_viol_m = px.violin(
            plot_df,
            x="Ship Mode",
            y="Profit Margin (%)",
            color="Ship Mode",
            color_discrete_sequence=[TEAL, CYAN, AMBER, CORAL],
            box=True,
            points="outliers",
            category_orders={"Ship Mode": ["Same Day", "First Class", "Second Class", "Standard Class"]},
        )
        fig_viol_m.update_traces(
            hovertemplate="<b>%{x}</b><br>Margin: %{y:.1f}%<extra></extra>"
        )
        apply_layout(fig_viol_m, title="Profit Margin Distribution by Ship Mode", height=440, showlegend=False)
        st.plotly_chart(fig_viol_m, width="stretch", config=CHART_CONFIG)

    # ── Cost-per-unit vs Shipping Days scatter ──
    st.markdown('<div class="panel-title">Cost Efficiency Frontier</div>', unsafe_allow_html=True)

    cost_col1, cost_col2 = st.columns(2)

    with cost_col1:
        fig_frontier = px.scatter(
            plot_df,
            x="Shipping Days",
            y="Cost Per Unit",
            color="Ship Mode",
            color_discrete_map={
                "Same Day": PURPLE, "First Class": TEAL,
                "Second Class": AMBER, "Standard Class": CORAL,
            },
            opacity=0.5,
            custom_data=["Region", "Division", "Route Efficiency Score"],
            category_orders={"Ship Mode": ["Same Day", "First Class", "Second Class", "Standard Class"]},
        )
        fig_frontier.update_traces(
            marker=dict(size=5, line=dict(width=0.3, color="#ffffff")),
            hovertemplate=(
                "Days: <b>%{x}</b><br>"
                "Cost/Unit: <b>$%{y:.2f}</b><br>"
                "Region: %{customdata[0]}<br>"
                "Division: %{customdata[1]}<br>"
                "Efficiency: %{customdata[2]:.2f}"
                "<extra></extra>"
            ),
        )
        apply_layout(fig_frontier, title="Cost Per Unit vs Shipping Days", height=460)
        st.plotly_chart(fig_frontier, width="stretch", config=CHART_CONFIG)

    with cost_col2:
        # ── Revenue Per Unit by Division ──
        div_stats = (
            df.groupby("Division")
            .agg(
                Avg_Revenue_Unit=("Revenue Per Unit", "mean"),
                Avg_Cost_Unit=("Cost Per Unit", "mean"),
                Avg_Margin=("Profit Margin (%)", "mean"),
                Orders=("Row ID", "count"),
            )
            .reset_index()
            .sort_values("Avg_Revenue_Unit", ascending=True)
        )

        fig_div = go.Figure()
        fig_div.add_trace(
            go.Bar(
                y=div_stats["Division"],
                x=div_stats["Avg_Revenue_Unit"],
                name="Revenue / Unit",
                orientation="h",
                marker_color=TEAL,
                text=div_stats["Avg_Revenue_Unit"].round(2),
                texttemplate="$%{text}",
                textposition="outside",
                customdata=div_stats[["Orders", "Avg_Margin"]].values,
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Revenue/Unit: <b>$%{x:.2f}</b><br>"
                    "Orders: <b>%{customdata[0]:,}</b><br>"
                    "Avg Margin: <b>%{customdata[1]:.1f}%</b>"
                    "<extra></extra>"
                ),
            )
        )
        fig_div.add_trace(
            go.Bar(
                y=div_stats["Division"],
                x=div_stats["Avg_Cost_Unit"],
                name="Cost / Unit",
                orientation="h",
                marker_color=CORAL,
                text=div_stats["Avg_Cost_Unit"].round(2),
                texttemplate="$%{text}",
                textposition="outside",
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Cost/Unit: <b>$%{x:.2f}</b>"
                    "<extra></extra>"
                ),
            )
        )
        apply_layout(fig_div, title="Revenue & Cost Per Unit by Division", height=460, barmode="group")
        fig_div.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(fig_div, width="stretch", config=CHART_CONFIG)

    # ── Cost Per Ship Day analysis ──
    st.markdown('<div class="panel-title">Cost Per Ship Day Analysis</div>', unsafe_allow_html=True)

    cpsd_col1, cpsd_col2 = st.columns(2)

    with cpsd_col1:
        # Filter out extreme outliers for better visualization
        cpsd_filtered = df[df["Cost_Per_Ship_Day"] < df["Cost_Per_Ship_Day"].quantile(0.95)].copy()

        cpsd_by_region = (
            cpsd_filtered.groupby("Region")
            .agg(
                Avg_CPSD=("Cost_Per_Ship_Day", "mean"),
                Median_CPSD=("Cost_Per_Ship_Day", "median"),
                Orders=("Row ID", "count"),
            )
            .reset_index()
            .sort_values("Avg_CPSD", ascending=False)
        )

        fig_cpsd = px.bar(
            cpsd_by_region,
            x="Region",
            y=["Avg_CPSD", "Median_CPSD"],
            barmode="group",
            color_discrete_sequence=[TEAL, AMBER],
            labels={"value": "Cost Per Ship Day ($)", "variable": "Metric"},
        )
        fig_cpsd.update_traces(
            hovertemplate="<b>%{x}</b><br>Value: <b>$%{y:.4f}</b><extra></extra>"
        )
        apply_layout(fig_cpsd, title="Avg vs Median Cost/Ship Day by Region", height=400)
        st.plotly_chart(fig_cpsd, width="stretch", config=CHART_CONFIG)

    with cpsd_col2:
        # ── Sales per ship day by mode ──
        spsd_by_mode = (
            df.groupby("Ship Mode")
            .agg(
                Avg_Sales_PSD=("Sales_Per_Ship_Day", "mean"),
                Avg_Profit_PSD=("Profit_Per_Ship_Day", "mean"),
                Orders=("Row ID", "count"),
            )
            .reset_index()
        )

        fig_spsd = go.Figure()
        fig_spsd.add_trace(
            go.Bar(
                x=spsd_by_mode["Ship Mode"],
                y=spsd_by_mode["Avg_Sales_PSD"],
                name="Sales / Ship Day",
                marker_color=TEAL,
                text=spsd_by_mode["Avg_Sales_PSD"].round(4),
                texttemplate="$%{text}",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Sales/Day: <b>$%{y:.4f}</b><extra></extra>",
            )
        )
        fig_spsd.add_trace(
            go.Bar(
                x=spsd_by_mode["Ship Mode"],
                y=spsd_by_mode["Avg_Profit_PSD"],
                name="Profit / Ship Day",
                marker_color=PURPLE,
                text=spsd_by_mode["Avg_Profit_PSD"].round(4),
                texttemplate="$%{text}",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Profit/Day: <b>$%{y:.4f}</b><extra></extra>",
            )
        )
        apply_layout(fig_spsd, title="Avg Sales & Profit Per Ship Day by Mode", height=400, barmode="group")
        st.plotly_chart(fig_spsd, width="stretch", config=CHART_CONFIG)


