import streamlit as st

from core import ACCENT, ACCENT_2, LINKS, SUCCESS, WARN, cards, html, section

html(f"""
<div class="hero" style="padding:2.6rem 2.4rem">
  <div class="eyebrow">About the project</div>
  <h1 style="font-size:2.3rem">Built by Om Ahir</h1>
  <p class="lead">Data Science Intern at Unified Mentor Pvt. Ltd. (April – July 2026). This was one of two end-to-end
  projects completed during the internship, using Nassau Candy Distributor as a case study.</p>
  <div style="margin-top:1.5rem">
    <a class="btn btn-primary" href="{LINKS['github']}" target="_blank">View source on GitHub</a>
    <a class="btn btn-ghost" href="{LINKS['paper']}" target="_blank">Research paper</a>
    <a class="btn btn-ghost" href="{LINKS['profile']}" target="_blank">More projects</a>
  </div>
</div>
""")

section("Tech stack", "Tools used")
groups = {
    "Language & data": ["Python", "Pandas", "NumPy"],
    "Analysis": ["Route aggregation", "Coefficient of variation", "Bottleneck analysis"],
    "Visualisation": ["Plotly", "Power BI"],
    "Delivery": ["Streamlit", "Streamlit Community Cloud", "Git & GitHub"],
}
cols = st.columns(len(groups))
for col, (name, tools) in zip(cols, groups.items()):
    with col:
        html(f'<div class="card"><h4>{name}</h4><div style="margin-top:.6rem">'
             + "".join(f'<span class="tag">{t}</span>' for t in tools) + "</div></div>")

section("Deliverables", "What was produced")
cards([
    ("APP", "This web app", "A multi-page site with a filterable dashboard, maps and drill-downs.", ACCENT),
    ("BI", "Power BI dashboard", "A companion report for business users.", ACCENT_2),
    ("DOC", "Research paper & summary", "An IEEE-style paper and a project summary.", SUCCESS),
    ("NB", "Analysis notebook", "The full pipeline from raw orders to route scores.", WARN),
])

section("Data", "About the dataset")
html("""
<div class="callout">Nassau Candy case-study data provided by Unified Mentor for the internship: order-level transactions
across the US and Canada. This is an educational project and is not affiliated with or endorsed by Nassau Candy Distributor.</div>
""")
