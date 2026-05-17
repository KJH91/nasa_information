import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.star_data import (
    SPECTRAL_COLORS, SPECTRAL_DESCRIPTIONS, STAR_TYPE_COLORS, STAR_TYPES,
    get_star_stats, load_stars,
)
from utils.styles import ai_status_badge, chart_defaults, label_badge, stat_row

stats = get_star_stats()
df = load_stars()

# ── Hero ───────────────────────────────────────────────────────────────────────
left, right = st.columns([3, 1], gap="large")
with left:
    st.markdown(label_badge("Stellar Classification Dataset"), unsafe_allow_html=True)
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.markdown("# Star Classification")
    st.markdown(
        "<p style='color:#6B7A99;font-size:1rem;max-width:560px;margin-top:0'>"
        f"<strong style='color:#C4CFDE'>{stats['total']} stars</strong> spanning six classification types — "
        "from dim brown dwarfs barely able to fuse hydrogen, to hypergiants so large "
        "they'd engulf Saturn if placed at the centre of our solar system."
        "</p>",
        unsafe_allow_html=True,
    )
with right:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    ai_status_badge()

st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

stat_row([
    ("Star types",      "6",                                              "Brown Dwarf → Hypergiant"),
    ("Hottest star",    f"{stats['temperature']['max']:,} K",             "vs Sun's 5,778 K"),
    ("Most luminous",   f"{stats['luminosity']['max']:,.0f}× Sun",        "absolute luminosity"),
    ("Largest radius",  f"{stats['radius']['max']:,.0f}× Sun",            "relative to solar radius"),
    ("Magnitude range", f"{stats['magnitude']['min']} to {stats['magnitude']['max']}", "absolute magnitude"),
])

st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
st.divider()

# ── Type overview ──────────────────────────────────────────────────────────────
st.markdown("### The six star types")

type_cols = st.columns(6, gap="small")
type_info = [
    (0, "Brown Dwarf",    "Failed stars — just below the mass threshold for hydrogen fusion. Cool, dim, and abundant."),
    (1, "Red Dwarf",      "The most common stars in the galaxy. Small and cool, but they burn for trillions of years."),
    (2, "White Dwarf",    "Burnt-out stellar cores. Earth-sized but extremely dense — the final stage for most stars."),
    (3, "Main Sequence",  "Normal hydrogen-fusing stars, including our Sun. The stable, productive middle age of a star."),
    (4, "Supergiant",     "Massive stars in their later years. Hundreds of times the Sun's size and thousands of times brighter."),
    (5, "Hypergiant",     "The most extreme stars known. Rare, short-lived, and staggering in every measurement."),
]

for col, (type_id, name, desc) in zip(type_cols, type_info):
    color = STAR_TYPE_COLORS[type_id]
    count = stats["type_counts"].get(type_id, 0)
    with col:
        st.markdown(
            f'<div style="border:1px solid #1A2640;border-top:2px solid {color};'
            f'border-radius:8px;padding:14px 12px;background:#0C1120;height:100%">'
            f'<p style="margin:0 0 4px 0;font-size:0.85rem;font-weight:700;color:{color}">{name}</p>'
            f'<p style="margin:0 0 8px 0;font-size:0.72rem;color:#3D4E6B">{count} stars</p>'
            f'<p style="margin:0;font-size:0.78rem;color:#6B7A99;line-height:1.45">{desc}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
st.divider()

# ── Temperature & luminosity spread ───────────────────────────────────────────
left, right = st.columns(2, gap="large")

with left:
    st.markdown("### Temperature by star type")
    st.markdown(
        "<p style='color:#6B7A99;font-size:0.85rem;margin-top:-8px'>"
        "Surface temperature in Kelvin. Our Sun sits at 5,778 K."
        "</p>",
        unsafe_allow_html=True,
    )
    fig = px.box(
        df,
        x="Type_Label",
        y="Temperature",
        color="Type_Label",
        color_discrete_map={STAR_TYPES[k]: v for k, v in STAR_TYPE_COLORS.items()},
        category_orders={"Type_Label": [STAR_TYPES[i] for i in range(6)]},
        labels={"Type_Label": "", "Temperature": "Temperature (K)"},
        points="all",
    )
    fig.update_traces(marker=dict(size=3, opacity=0.5))
    fig.add_hline(
        y=5778, line_dash="dot", line_color="#3D4E6B", line_width=1,
        annotation_text="Our Sun", annotation_font_color="#3D4E6B", annotation_font_size=10,
    )
    layout = chart_defaults(340)
    layout.update(showlegend=False)
    layout["xaxis"]["tickangle"] = -20
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("### Luminosity by star type")
    st.markdown(
        "<p style='color:#6B7A99;font-size:0.85rem;margin-top:-8px'>"
        "Luminosity relative to the Sun, on a log scale. The range spans 10 billion-fold."
        "</p>",
        unsafe_allow_html=True,
    )
    import numpy as np
    df_plot = df.copy()
    df_plot["log_L"] = np.log10(df_plot["L"].clip(lower=1e-5))
    fig2 = px.box(
        df_plot,
        x="Type_Label",
        y="log_L",
        color="Type_Label",
        color_discrete_map={STAR_TYPES[k]: v for k, v in STAR_TYPE_COLORS.items()},
        category_orders={"Type_Label": [STAR_TYPES[i] for i in range(6)]},
        labels={"Type_Label": "", "log_L": "Luminosity (log₁₀ L/L☉)"},
        points="all",
    )
    fig2.update_traces(marker=dict(size=3, opacity=0.5))
    fig2.add_hline(
        y=0, line_dash="dot", line_color="#3D4E6B", line_width=1,
        annotation_text="Sun = 1 L☉", annotation_font_color="#3D4E6B", annotation_font_size=10,
    )
    layout2 = chart_defaults(340)
    layout2.update(showlegend=False)
    layout2["xaxis"]["tickangle"] = -20
    fig2.update_layout(**layout2)
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── Spectral class explainer ───────────────────────────────────────────────────
st.markdown("### Spectral classification — OBAFGKM")
st.markdown(
    "<p style='color:#6B7A99;font-size:0.85rem'>"
    "Stars are assigned a spectral class based on their surface temperature. "
    "Astronomers remember the sequence with the mnemonic: "
    "<em>\"Oh Be A Fine Girl, Kiss Me\"</em>."
    "</p>",
    unsafe_allow_html=True,
)
st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

spec_cols = st.columns(7, gap="small")
for col, cls in zip(spec_cols, ["O", "B", "A", "F", "G", "K", "M"]):
    count = stats["spectral_counts"].get(cls, 0)
    color = SPECTRAL_COLORS.get(cls, "#888")
    desc = SPECTRAL_DESCRIPTIONS.get(cls, "")
    with col:
        st.markdown(
            f'<div style="text-align:center;border:1px solid #1A2640;border-radius:8px;'
            f'padding:14px 8px;background:#0C1120">'
            f'<div style="font-size:1.6rem;font-weight:800;color:{color};'
            f'text-shadow:0 0 20px {color}40;margin-bottom:4px">{cls}</div>'
            f'<div style="font-size:0.72rem;color:#3D4E6B;margin-bottom:6px">{count} stars</div>'
            f'<div style="font-size:0.72rem;color:#6B7A99;line-height:1.4">{desc}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)

# Quick note on what to explore next
st.divider()
st.markdown(
    "<p style='color:#6B7A99;font-size:0.88rem'>"
    "Use the <strong style='color:#C4CFDE'>HR Diagram</strong> page to see all 240 stars plotted "
    "together — this is the most important visualisation in stellar astronomy and reveals the "
    "patterns that govern a star's entire lifecycle. The <strong style='color:#C4CFDE'>Explorer</strong> "
    "lets you filter by any property and get an AI-generated profile of individual stars."
    "</p>",
    unsafe_allow_html=True,
)
st.caption("Dataset: Stellar Classification — 240 labelled stars across 6 types")
