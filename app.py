import streamlit as st

from core import footer, inject_css

st.set_page_config(
    page_title="Nassau Candy · Shipping Route Efficiency",
    page_icon=":material/local_shipping:",
    layout="wide",
    initial_sidebar_state="auto",
)
inject_css()

pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/dashboard.py", title="Dashboard", icon=":material/insights:", url_path="dashboard"),
    st.Page("views/methodology.py", title="Methodology", icon=":material/schema:", url_path="methodology"),
    st.Page("views/insights.py", title="Insights", icon=":material/lightbulb:", url_path="insights"),
    st.Page("views/about.py", title="About", icon=":material/person:", url_path="about"),
]

st.navigation(pages, position="top").run()
footer()
