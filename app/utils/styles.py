import streamlit as st

# ── Colour tokens ──────────────────────────────────────────────────────────────
COLORS = {
    "bg":          "#05080F",
    "surface":     "#0C1120",
    "surface_alt": "#101828",
    "border":      "#1A2640",
    "border_light":"#243350",
    "text":        "#E8EDF5",
    "text_muted":  "#6B7A99",
    "text_dim":    "#3D4E6B",
    "accent":      "#3B82F6",   # blue — primary interactive
    "orange":      "#F97316",   # for asteroid/orbital data
    "green":       "#22C55E",
    "red":         "#EF4444",
    "amber":       "#F59E0B",
    "purple":      "#A855F7",
}

GLOBAL_CSS = """
<style>
/* ── Typography ───────────────────────────────────────────────────────── */
h1 {
    font-size: 2rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.03em !important;
    line-height: 1.15 !important;
    margin-bottom: 0.25rem !important;
}
h2 {
    font-size: 1.4rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em !important;
}
h3 {
    font-size: 1.05rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.01em !important;
    color: #C4CFDE !important;
}
p { line-height: 1.65 !important; }

/* ── Layout ───────────────────────────────────────────────────────────── */
[data-testid="stMainBlockContainer"] {
    padding-top: 2rem !important;
    padding-bottom: 3rem !important;
}
[data-testid="stVerticalBlockBorderWrapper"] { border: none !important; }

/* ── Sidebar ──────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background-color: #070B14 !important;
    border-right: 1px solid #12192B !important;
}
[data-testid="stSidebarContent"] { padding-top: 1.5rem !important; }
[data-testid="stSidebarNav"] li { padding: 1px 0 !important; }
[data-testid="stSidebarNav"] a {
    border-radius: 6px !important;
    padding: 6px 10px !important;
    font-size: 0.88rem !important;
}
[data-testid="stSidebarNavSeparator"] {
    margin: 12px 0 4px 0 !important;
    opacity: 0.3 !important;
}

/* ── Native metrics ───────────────────────────────────────────────────── */
[data-testid="stMetric"] {
    background: #0C1120 !important;
    border: 1px solid #1A2640 !important;
    border-radius: 8px !important;
    padding: 16px 20px !important;
}
[data-testid="stMetricLabel"] > div {
    font-size: 0.7rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.07em !important;
    color: #6B7A99 !important;
}
[data-testid="stMetricValue"] {
    font-size: 1.65rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
}
[data-testid="stMetricDelta"] { font-size: 0.78rem !important; }

/* ── Buttons ──────────────────────────────────────────────────────────── */
.stButton > button {
    border-radius: 6px !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
    letter-spacing: 0.01em !important;
    border: 1px solid #1A2640 !important;
    transition: background 0.15s, border-color 0.15s !important;
}
[data-testid="baseButton-primary"] {
    background: #1D4ED8 !important;
    border-color: #1D4ED8 !important;
    color: white !important;
}
[data-testid="baseButton-primary"]:hover {
    background: #2563EB !important;
    border-color: #2563EB !important;
}

/* ── Expanders ────────────────────────────────────────────────────────── */
[data-testid="stExpander"] {
    border: 1px solid #1A2640 !important;
    border-radius: 8px !important;
    background: #0C1120 !important;
}
[data-testid="stExpander"] summary {
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    color: #8B9CC0 !important;
}

/* ── Tabs ─────────────────────────────────────────────────────────────── */
[data-baseweb="tab-list"] {
    background: transparent !important;
    gap: 2px !important;
}
[data-baseweb="tab"] {
    border-radius: 6px !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    padding: 6px 14px !important;
}

/* ── Inputs ───────────────────────────────────────────────────────────── */
[data-testid="stTextInput"] input,
[data-testid="stSelectbox"] > div > div {
    border-radius: 6px !important;
    border-color: #1A2640 !important;
    background: #0C1120 !important;
    font-size: 0.88rem !important;
}

/* ── Dataframes ───────────────────────────────────────────────────────── */
[data-testid="stDataFrame"] {
    border-radius: 8px !important;
    border: 1px solid #1A2640 !important;
    overflow: hidden !important;
}

/* ── Dividers ─────────────────────────────────────────────────────────── */
hr {
    border-color: #12192B !important;
    margin: 2rem 0 !important;
}

/* ── Captions ─────────────────────────────────────────────────────────── */
[data-testid="stCaptionContainer"] p {
    color: #3D4E6B !important;
    font-size: 0.78rem !important;
}

/* ── Alerts ───────────────────────────────────────────────────────────── */
[data-testid="stAlert"] { border-radius: 8px !important; }

/* ── Chat ─────────────────────────────────────────────────────────────── */
[data-testid="stChatMessage"] {
    border-radius: 10px !important;
    border: 1px solid #1A2640 !important;
    background: #0C1120 !important;
}
[data-testid="stChatInput"] textarea {
    border-radius: 8px !important;
    border-color: #1A2640 !important;
}

/* ── Sliders ──────────────────────────────────────────────────────────── */
[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
    background: #3B82F6 !important;
    border-color: #3B82F6 !important;
}
</style>
"""


def inject_styles():
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def stat_row(items: list[tuple]):
    """
    Render a clean row of native st.metric() widgets.
    items: list of (label, value, delta=None, delta_color="off")
    """
    cols = st.columns(len(items), gap="small")
    for col, item in zip(cols, items):
        with col:
            label, value = item[0], item[1]
            delta = item[2] if len(item) > 2 else None
            delta_color = item[3] if len(item) > 3 else "off"
            st.metric(label, value, delta=delta, delta_color=delta_color)


def section(title: str, subtitle: str = ""):
    """Render a clean section heading."""
    st.markdown(f"**{title}**" + (f" <span style='color:#3D4E6B;font-size:0.85rem;font-weight:400;margin-left:8px'>{subtitle}</span>" if subtitle else ""), unsafe_allow_html=True)


def label_badge(text: str, color: str = "#1A2640", text_color: str = "#6B8FCC") -> str:
    return (
        f'<span style="display:inline-block;background:{color};color:{text_color};'
        f'font-size:0.7rem;font-weight:700;letter-spacing:0.07em;text-transform:uppercase;'
        f'padding:3px 9px;border-radius:4px">{text}</span>'
    )


def ai_status_badge():
    from utils.ollama_client import OLLAMA_MODEL, is_available
    if is_available():
        st.markdown(
            f'<div style="text-align:right">'
            f'{label_badge("AI ONLINE", "#0F2A1A", "#22C55E")} '
            f'<span style="color:#3D4E6B;font-size:0.75rem">{OLLAMA_MODEL}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div style="text-align:right">'
            f'{label_badge("AI OFFLINE", "#2A0F0F", "#EF4444")}'
            f'</div>',
            unsafe_allow_html=True,
        )


def chart_defaults(height: int = 340) -> dict:
    """Common layout kwargs for plotly figures."""
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8B9CC0", size=12, family="-apple-system, BlinkMacSystemFont, sans-serif"),
        margin=dict(t=24, b=16, l=0, r=8),
        height=height,
        xaxis=dict(
            gridcolor="#12192B",
            zerolinecolor="#12192B",
            tickfont=dict(color="#6B7A99", size=11),
            title_font=dict(color="#6B7A99", size=11),
            linecolor="#1A2640",
        ),
        yaxis=dict(
            gridcolor="#12192B",
            zerolinecolor="#12192B",
            tickfont=dict(color="#6B7A99", size=11),
            title_font=dict(color="#6B7A99", size=11),
            linecolor="#1A2640",
        ),
        legend=dict(
            font=dict(color="#8B9CC0", size=11),
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
        ),
        hoverlabel=dict(
            bgcolor="#0C1120",
            bordercolor="#1A2640",
            font=dict(color="#E8EDF5", size=12),
        ),
    )
