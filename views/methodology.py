import streamlit as st

from core import ACCENT, ACCENT_2, DANGER, SUCCESS, WARN, callout, cards, html, section, steps

html("""
<div class="section" style="margin-top:0">
  <div class="eyebrow">Methodology</div>
  <h1 class="sec-title" style="font-size:2.4rem">How the analysis was built</h1>
  <p class="sec-sub">A descriptive and diagnostic analysis (no predictive model): compute lead time for every order,
  aggregate it along each route, and score routes on speed and consistency.</p>
</div>
""")

section("Pipeline", "Six steps from raw orders to insights")
steps([
    ("Load and validate", "10,194 order lines and 18 columns, with no missing values. Dates were parsed and types checked."),
    ("Lead time", "Shipping lead time = ship date − order date, in days. This is the core KPI for every route."),
    ("Feature engineering", "Year, month and quarter; profit margin; cost and revenue per unit; cost, sales and profit per ship day; "
     "a delay flag; and a Standard vs Expedited ship category."),
    ("Route building", "Three levels of routes: factory → region, factory → state, and region → state → city."),
    ("Route scoring", "For each route: order count, mean, median, standard deviation and coefficient of variation of lead time, "
     "combined into a composite Route Efficiency Score."),
    ("Diagnosis and delivery", "Bottleneck analysis against the overall average, ship-mode comparison, trends and profitability. "
     "Delivered in this app and a Power BI dashboard."),
])

section("Key concepts", "The measures behind the dashboard")
c1, c2 = st.columns(2)
with c1:
    callout("<b>Shipping lead time</b>: days from order to shipment. Lower is better.", ACCENT)
    callout("<b>Coefficient of variation (CV%)</b>: standard deviation ÷ mean × 100. It measures consistency and can be compared across routes.", ACCENT)
    callout("<b>Route Efficiency Score</b>: combines normalised lead time and normalised CV. Higher means faster and more consistent.", ACCENT)
with c2:
    callout("<b>Delay flag</b>: an order is marked Delayed when its lead time is above the delay threshold.", WARN)
    callout("<b>Bottleneck</b>: a region or state whose lead time is worse than the overall baseline, especially at high volume.", WARN)
    callout("<b>Minimum sample size</b>: states need at least 20 orders and cities at least 10 before they are ranked, because tiny samples are unreliable.", WARN)

section("Data quality", "An important caveat")
callout("<b>The ship dates in this case-study dataset are not realistic.</b> Every order has a lead time between 904 and 1,642 days "
        "(2.5 to 4.5 years), so the absolute day counts can't be taken literally. The analysis focuses on <b>relative</b> differences "
        "between routes and ship modes, and recommends fixing the date pipeline as a first step.", DANGER)

section("Tools", "Stack")
cards([
    ("PY", "Python", "Pandas and NumPy for cleaning, features and aggregation.", ACCENT),
    ("VIZ", "Plotly & Streamlit", "Interactive charts and this multi-page web app.", ACCENT_2),
    ("BI", "Power BI", "A companion dashboard for business users.", SUCCESS),
    ("GIT", "Git & GitHub", "Version control and deployment to Streamlit Community Cloud.", WARN),
])
