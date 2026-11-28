"""Shared theme, data loading and UI building blocks for the Nassau Candy route-efficiency site."""
from pathlib import Path
import textwrap

import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).parent

LINKS = {
    "github": "https://github.com/ommahir7447/Project-2_-Factory-to-Customer-Shipping-Route-Efficiency-Analysis-for-Nassau-Candy-Distributor-",
    "profile": "https://github.com/ommahir7447",
    "paper": "https://drive.google.com/file/d/1OiCcasCdxDCO7zgJapPt1AbcQHjImfDC/view?usp=sharing",
}

# ── Design tokens ────────────────────────────────────────────────────────────
ACCENT = "#2dd4bf"
ACCENT_2 = "#a78bfa"
DANGER = "#fb7185"
SUCCESS = "#34d399"
WARN = "#fbbf24"
MUTED = "#8a94a8"
GRID = "rgba(148,163,184,0.10)"

MODE_ORDER = ["Same Day", "First Class", "Second Class", "Standard Class"]
MODE_COLORS = {"Same Day": "#a78bfa", "First Class": "#2dd4bf", "Second Class": "#fbbf24", "Standard Class": "#fb7185"}
REGION_COLORS = {"Pacific": "#2dd4bf", "Atlantic": "#60a5fa", "Interior": "#fbbf24", "Gulf": "#fb7185"}
SEQ_GOOD_BAD = [[0, "#2dd4bf"], [0.5, "#fbbf24"], [1, "#fb7185"]]
SEQ_BAD_GOOD = [[0, "#fb7185"], [0.5, "#fbbf24"], [1, "#2dd4bf"]]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --bg: #070a13; --surface: #0d1220; --surface-2: #111830; --border: #1b2338;
  --text: #e6eaf2; --muted: #8a94a8; --faint: #5b6478;
  --accent: #2dd4bf; --accent-strong: #14b8a6; --accent-2: #a78bfa;
  --danger: #fb7185; --success: #34d399; --warn: #fbbf24;
}
html, body, .stApp, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }
.stApp { background: radial-gradient(1200px 600px at 85% -10%, rgba(20,184,166,0.12), transparent 60%), var(--bg); color: var(--text); }

/* Header / top navigation */
header[data-testid="stHeader"] { background: rgba(7,10,19,0.82); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px); border-bottom: 1px solid var(--border); }
[data-testid="stAppDeployButton"], #MainMenu, footer { display: none !important; }

.block-container { max-width: 1240px; padding-top: 5.5rem !important; padding-bottom: 2rem !important; }
section[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--border); }

/* Typography */
h1, h2, h3, h4 { letter-spacing: -0.02em; }
.eyebrow { font-size: .72rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; color: var(--accent); margin-bottom: .6rem; }
.sec-title { font-size: 1.85rem; font-weight: 800; color: var(--text); line-height: 1.2; margin: 0 0 .5rem; }
.sec-sub { color: var(--muted); font-size: 1rem; max-width: 720px; line-height: 1.6; margin-bottom: 1.6rem; }
.section { margin: 3.5rem 0 1rem; }
.muted { color: var(--muted); }

/* Hero */
.hero { position: relative; padding: 3.5rem 3rem; border: 1px solid var(--border); border-radius: 24px; overflow: hidden;
  background: linear-gradient(135deg, rgba(20,184,166,0.16), rgba(167,139,250,0.06) 55%, rgba(13,18,32,0.6)); }
.hero::after { content: ""; position: absolute; inset: 0; pointer-events: none;
  background-image: linear-gradient(var(--border) 1px, transparent 1px), linear-gradient(90deg, var(--border) 1px, transparent 1px);
  background-size: 44px 44px; opacity: .35; mask-image: radial-gradient(ellipse at 80% 20%, black, transparent 70%); }
.hero > * { position: relative; z-index: 1; }
.pill { display: inline-flex; align-items: center; gap: .5rem; font-size: .75rem; font-weight: 600; color: var(--accent);
  border: 1px solid rgba(45,212,191,.35); background: rgba(45,212,191,.08); padding: .35rem .8rem; border-radius: 999px; margin-bottom: 1.25rem; }
.pill .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--success); box-shadow: 0 0 10px var(--success); }
.hero h1 { padding: 0 !important; font-size: clamp(2rem, 4.2vw, 3.3rem); font-weight: 800; line-height: 1.08; margin: 0 0 1rem; color: #fff; }
.hero h1 .grad { background: linear-gradient(90deg, #5eead4, #a78bfa); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.hero p.lead { font-size: 1.1rem; color: #b6bfd1; max-width: 680px; line-height: 1.65; margin: 0; }
.hero-meta { display: flex; flex-wrap: wrap; gap: 1.5rem; margin-top: 1.75rem; font-size: .82rem; color: var(--muted); }
.hero-meta b { color: var(--text); font-weight: 600; }

/* Stat cards */
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 1rem; margin: 1.5rem 0; }
.stat { background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: 1.25rem 1.35rem; position: relative; overflow: hidden; transition: border-color .2s, transform .2s; }
.stat:hover { border-color: rgba(45,212,191,.45); transform: translateY(-2px); }
.stat::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: var(--c, var(--accent)); }
.stat .lbl { font-size: .7rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--faint); }
.stat .val { font-size: 1.9rem; font-weight: 800; color: var(--text); margin: .35rem 0 .15rem; font-variant-numeric: tabular-nums; }
.stat .sub { font-size: .8rem; color: var(--muted); }

/* Feature cards */
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1rem; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 18px; padding: 1.5rem; height: 100%; transition: border-color .2s, background .2s; }
.card:hover { border-color: rgba(45,212,191,.4); background: var(--surface-2); }
.card .ic { width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center; font-weight: 800; font-size: .85rem;
  color: var(--c, var(--accent)); background: color-mix(in srgb, var(--c, var(--accent)) 14%, transparent); margin-bottom: 1rem; }
.card h4 { font-size: 1.05rem; font-weight: 700; color: var(--text); margin: 0 0 .45rem; }
.card p { font-size: .9rem; color: var(--muted); line-height: 1.6; margin: 0; }

/* Steps / timeline */
.steps { display: grid; gap: .85rem; }
.step { display: grid; grid-template-columns: 52px 1fr; gap: 1rem; background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: 1.2rem 1.35rem; }
.step .n { width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; font-weight: 700; font-family: 'JetBrains Mono', monospace;
  color: var(--accent); border: 1px solid rgba(45,212,191,.4); background: rgba(45,212,191,.08); }
.step h4 { margin: 0 0 .3rem; font-size: 1rem; color: var(--text); }
.step p { margin: 0; color: var(--muted); font-size: .9rem; line-height: 1.6; }

/* Callouts */
.callout { border: 1px solid var(--border); border-left: 3px solid var(--c, var(--accent)); background: var(--surface); border-radius: 0 14px 14px 0; padding: 1rem 1.25rem; margin: .6rem 0; color: #c7cede; font-size: .92rem; line-height: 1.6; }
.callout b { color: var(--text); }
.tag { display: inline-block; font-size: .72rem; font-weight: 600; padding: .2rem .6rem; border-radius: 999px; border: 1px solid var(--border); color: var(--muted); margin: 0 .35rem .35rem 0; background: var(--surface); }

/* Dashboard bits */
.panel-title { font-size: .78rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); margin: .25rem 0 .75rem; display: flex; align-items: center; gap: .5rem; }
.panel-title::before { content: ""; width: 3px; height: 12px; border-radius: 2px; background: var(--accent); }
.alert-row { display: flex; justify-content: space-between; align-items: center; padding: .7rem .9rem; border: 1px solid var(--border); border-left: 3px solid var(--c); border-radius: 0 10px 10px 0; background: var(--surface); margin-bottom: .45rem; font-size: .85rem; }
.alert-row b { font-size: 1.05rem; font-variant-numeric: tabular-nums; }
.legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: .45rem; vertical-align: middle; }

/* Streamlit widgets */
.stTabs [data-baseweb="tab-list"] { gap: .25rem; border-bottom: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] { font-weight: 600; font-size: .88rem; padding: .7rem 1.1rem; color: var(--muted); }
.stTabs [aria-selected="true"] { color: var(--text) !important; }
[data-testid="stPlotlyChart"] { background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: .75rem .75rem .25rem; }
[data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }
[data-testid="stPageLink"] a { border: 1px solid var(--border); background: var(--surface); border-radius: 12px; padding: .55rem 1rem; transition: border-color .2s, background .2s; }
[data-testid="stPageLink"] a:hover { border-color: var(--accent); background: var(--surface-2); }
a.btn { display: inline-block; text-decoration: none !important; font-weight: 600; font-size: .9rem; padding: .7rem 1.2rem; border-radius: 12px; margin: .25rem .5rem .25rem 0; }
a.btn-primary { background: var(--accent-strong); color: #fff !important; }
a.btn-primary:hover { background: #0d9488; }
a.btn-ghost { border: 1px solid var(--border); color: var(--text) !important; background: var(--surface); }
a.btn-ghost:hover { border-color: var(--accent); }

/* Native metrics */
div[data-testid="stMetric"] { background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: 1rem 1.2rem; }
div[data-testid="stMetric"] label { color: var(--faint) !important; font-size: .72rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; }
div[data-testid="stMetricValue"] { font-weight: 800; }

/* Footer */
.site-footer { margin-top: 4rem; padding: 2rem 0 .5rem; border-top: 1px solid var(--border); display: flex; flex-wrap: wrap; justify-content: space-between; gap: 1rem; color: var(--faint); font-size: .82rem; }
.site-footer a { color: var(--muted) !important; text-decoration: none; margin-left: 1.25rem; }
.site-footer a:hover { color: var(--accent) !important; }

@media (max-width: 760px) {
  .hero { padding: 2rem 1.4rem; }
  .sec-title { font-size: 1.45rem; }
  .site-footer a { margin: 0 1rem 0 0; }
}
</style>
"""


# ── HTML helpers ─────────────────────────────────────────────────────────────
def html(markup: str) -> None:
    """Render raw HTML. Lines are de-indented so Markdown never treats them as code blocks."""
    clean = "\n".join(line.strip() for line in textwrap.dedent(markup).splitlines() if line.strip())
    st.markdown(clean, unsafe_allow_html=True)


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def section(eyebrow: str, title: str, sub: str = "") -> None:
    sub_html = f'<p class="sec-sub">{sub}</p>' if sub else ""
    html(f'<div class="section"><div class="eyebrow">{eyebrow}</div><h2 class="sec-title">{title}</h2>{sub_html}</div>')


def stats(items) -> None:
    """items: iterable of (label, value, sub, color)."""
    small = ' style="font-size:1.35rem;line-height:2.3rem"'
    cells = "".join(
        f'<div class="stat" style="--c:{c}"><div class="lbl">{l}</div>'
        f'<div class="val"{small if len(str(v)) > 10 else ""}>{v}</div>'
        f'<div class="sub">{s}</div></div>'
        for l, v, s, c in items
    )
    html(f'<div class="stats">{cells}</div>')


def cards(items) -> None:
    """items: iterable of (badge, title, body, color)."""
    cells = "".join(
        f'<div class="card" style="--c:{c}"><div class="ic">{b}</div><h4>{t}</h4><p>{body}</p></div>'
        for b, t, body, c in items
    )
    html(f'<div class="cards">{cells}</div>')


def steps(items) -> None:
    """items: iterable of (title, body)."""
    cells = "".join(
        f'<div class="step"><div class="n">{i:02d}</div><div><h4>{t}</h4><p>{b}</p></div></div>'
        for i, (t, b) in enumerate(items, 1)
    )
    html(f'<div class="steps">{cells}</div>')


def callout(body: str, color: str = ACCENT) -> None:
    html(f'<div class="callout" style="--c:{color}">{body}</div>')


def panel_title(text: str) -> None:
    html(f'<div class="panel-title">{text}</div>')


def footer() -> None:
    html(f"""
    <div class="site-footer">
      <div>© 2026 Om Ahir · Data Science Internship Project · Unified Mentor Pvt. Ltd. · Case-study data</div>
      <div><a href="{LINKS['github']}" target="_blank">Source code</a><a href="{LINKS['profile']}" target="_blank">GitHub</a></div>
    </div>""")


# ── Charts ───────────────────────────────────────────────────────────────────
def rgba(hex_color: str, alpha: float = 0.15) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def style_fig(fig, title: str = "", height: int = 420, legend_top: bool = True):
    fig.update_layout(
        height=height,
        title=dict(text=title, font=dict(color="#c7cede", size=14, family="Inter"), x=0.01, xanchor="left"),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=MUTED, family="Inter", size=12),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#0d1220", bordercolor="#1b2338", font=dict(color="#e6eaf2", family="Inter", size=12)),
        margin=dict(l=8, r=8, t=56 if title else 16, b=8),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#b6bfd1", size=11),
                    orientation="h", yanchor="top", y=-0.08, xanchor="left", x=0),
    )
    fig.update_traces(cliponaxis=False, selector=dict(type="bar"))
    fig.update_xaxes(showgrid=False, linecolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


CHART_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}


# ── Data ─────────────────────────────────────────────────────────────────────
STATE_CODE_MAP = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO",
    "Connecticut": "CT", "Delaware": "DE", "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA",
    "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA",
    "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO", "Montana": "MT",
    "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
    "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
    "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(BASE_DIR / "Nassau_Candy_Preprocessed.csv")
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="mixed")
    df["State_Code"] = df["State/Province"].map(STATE_CODE_MAP)
    return df


def route_table(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Per-route aggregates: volume, speed, consistency (CV%) and on-time rate."""
    g = df.groupby(by).agg(
        Orders=("Row ID", "count"),
        Avg_Days=("Shipping Days", "mean"),
        Median_Days=("Shipping Days", "median"),
        Std_Days=("Shipping Days", "std"),
        Efficiency=("Route Efficiency Score", "mean"),
        On_Time=("Delay Flag", lambda x: (1 - x.mean()) * 100),
        Sales=("Sales", "sum"),
        Profit=("Gross Profit", "sum"),
    ).reset_index()
    g["CV %"] = (g["Std_Days"] / g["Avg_Days"] * 100).fillna(0)
    return g
