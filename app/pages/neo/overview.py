import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.neo_data import get_neo_stats, load_neo
from utils.styles import ai_status_badge, chart_defaults, label_badge, stat_row

stats = get_neo_stats()
df = load_neo()

# ── Hero ───────────────────────────────────────────────────────────────────────
left, right = st.columns([3, 1], gap="large")
with left:
    st.markdown(label_badge("NASA · NeoWs API"), unsafe_allow_html=True)
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.markdown("# NEO Close Approach Events")
    st.markdown(
        f"<p style='color:#6B7A99;font-size:1rem;max-width:560px;margin-top:0'>"
        f"<strong style='color:#C4CFDE'>{stats['total']:,} recorded close approaches</strong> "
        f"between near-Earth objects and Earth — from barely-a-miss to comfortable fly-bys, "
        f"spanning decades of observation."
        f"</p>",
        unsafe_allow_html=True,
    )
with right:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    ai_status_badge()

st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

# ── Key numbers ────────────────────────────────────────────────────────────────
stat_row([
    ("Approach events",    f"{stats['total']:,}",                                  "all orbiting Earth"),
    ("Hazardous",          f"{stats['hazardous_count']:,}",                        f"{stats['hazardous_pct']}% of total"),
    ("Closest ever",       f"{stats['miss_distance']['min_km']:,.0f} km",          "(2020 VT4)"),
    ("Fastest ever",       f"{stats['velocity']['max_kmh']/1000:,.0f}k km/h",     "(2019 EJ3)"),
    ("Largest object",     f"{stats['diameter']['max_km']:.1f} km",               "estimated diameter"),
])

st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
st.divider()

# ── Main charts ────────────────────────────────────────────────────────────────
left, right = st.columns(2, gap="large")

with left:
    st.markdown("### Miss distance distribution")
    st.markdown(
        "<p style='color:#6B7A99;font-size:0.85rem;margin-top:-8px'>"
        "How close did these objects actually come? The dotted line marks the Moon's distance."
        "</p>",
        unsafe_allow_html=True,
    )
    fig = px.histogram(
        df, x="miss_distance",
        color="hazardous",
        color_discrete_map={True: "#EF4444", False: "#3B82F6"},
        barmode="overlay",
        nbins=70,
        opacity=0.75,
        labels={"miss_distance": "Miss distance (km)", "hazardous": "Hazardous"},
    )
    fig.add_vline(
        x=384400, line_dash="dot", line_color="#334466", line_width=1.5,
        annotation_text="Moon", annotation_font_color="#3D4E6B", annotation_font_size=10,
    )
    fig.add_vline(
        x=35786, line_dash="dot", line_color="#223355", line_width=1,
        annotation_text="GEO", annotation_font_color="#3D4E6B", annotation_font_size=10,
        annotation_position="bottom right",
    )
    layout = chart_defaults(320)
    layout["xaxis"]["title"] = "Miss distance (km)"
    layout["yaxis"]["title"] = "Approaches"
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("### Speed at closest approach")
    st.markdown(
        "<p style='color:#6B7A99;font-size:0.85rem;margin-top:-8px'>"
        "Relative velocity in km/h. A bullet travels ~3,600 km/h for comparison."
        "</p>",
        unsafe_allow_html=True,
    )
    fig2 = px.histogram(
        df, x="relative_velocity",
        color="hazardous",
        color_discrete_map={True: "#EF4444", False: "#F97316"},
        barmode="overlay",
        nbins=70,
        opacity=0.75,
        labels={"relative_velocity": "Speed (km/h)", "hazardous": "Hazardous"},
    )
    avg_v = stats["velocity"]["avg_kmh"]
    fig2.add_vline(
        x=avg_v, line_dash="dash", line_color="#3D4E6B", line_width=1.5,
        annotation_text=f"avg {avg_v:,.0f}", annotation_font_color="#3D4E6B", annotation_font_size=10,
    )
    layout2 = chart_defaults(320)
    layout2["xaxis"]["title"] = "Speed (km/h)"
    layout2["yaxis"]["title"] = "Approaches"
    fig2.update_layout(**layout2)
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── Size distribution ──────────────────────────────────────────────────────────
st.markdown("### Size distribution")
st.markdown(
    "<p style='color:#6B7A99;font-size:0.85rem;margin-top:-8px'>"
    "Estimated max diameter on a log scale — the range spans from car-sized to larger than a city."
    "</p>",
    unsafe_allow_html=True,
)

fig3 = px.histogram(
    x=np.log10(df["est_diameter_max"].clip(lower=1e-5)),
    color=df["hazardous"].map({True: "Hazardous", False: "Not hazardous"}),
    color_discrete_map={"Hazardous": "#EF4444", "Not hazardous": "#3B82F6"},
    barmode="overlay",
    nbins=70,
    opacity=0.75,
    labels={"x": "Estimated max diameter", "color": ""},
)
fig3.update_xaxes(
    tickvals=[-2, -1, -0.5, 0, 0.5, 1, 1.5, 2],
    ticktext=["10 m", "100 m", "300 m", "1 km", "3 km", "10 km", "30 km", "100 km"],
)
layout3 = chart_defaults(300)
layout3["xaxis"]["title"] = "Estimated max diameter"
layout3["yaxis"]["title"] = "Approaches"
fig3.update_layout(**layout3)
st.plotly_chart(fig3, use_container_width=True)

st.divider()

# ── Record holders ─────────────────────────────────────────────────────────────
st.markdown("### Record holders")
st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

records = [
    ("Closest approach", stats["closest"][0]["name"],
     f"{stats['closest'][0]['miss_distance']:,.0f} km",
     f"That's {stats['closest'][0]['miss_distance']/384400:.3f}× the Moon's distance",
     "#22C55E", stats["closest"][0]["hazardous"]),
    ("Fastest approach", stats["fastest"][0]["name"],
     f"{stats['fastest'][0]['relative_velocity']:,.0f} km/h",
     f"{stats['fastest'][0]['relative_velocity']/3600:.1f} km every second",
     "#F59E0B", stats["fastest"][0]["hazardous"]),
    ("Largest object", stats["largest"][0]["name"],
     f"{stats['largest'][0]['est_diameter_max']:.2f} km wide",
     f"Abs. magnitude {stats['largest'][0].get('absolute_magnitude', '—')}",
     "#A855F7", stats["largest"][0]["hazardous"]),
    ("Highest danger score", stats["most_dangerous"][0]["name"],
     f"Score: {stats['most_dangerous'][0]['danger_score']:.4f}",
     "Composite of size, speed, proximity",
     "#EF4444", stats["most_dangerous"][0]["hazardous"]),
]

cols = st.columns(4, gap="medium")
for col, (title, name, value, note, color, hazardous) in zip(cols, records):
    with col:
        haz_html = (
            f'<span style="color:#EF4444;font-size:0.72rem;font-weight:600">⬤ Hazardous</span>'
            if hazardous else
            f'<span style="color:#22C55E;font-size:0.72rem;font-weight:600">⬤ Not hazardous</span>'
        )
        st.markdown(
            f'<div style="border:1px solid #1A2640;border-top:2px solid {color};'
            f'border-radius:8px;padding:16px 18px;background:#0C1120">'
            f'<p style="margin:0 0 8px 0;font-size:0.7rem;font-weight:700;'
            f'letter-spacing:0.07em;text-transform:uppercase;color:#3D4E6B">{title}</p>'
            f'<p style="margin:0 0 2px 0;font-size:0.92rem;font-weight:600;'
            f'color:#C4CFDE;line-height:1.3">{name}</p>'
            f'<p style="margin:0 0 6px 0;font-size:1.1rem;font-weight:700;color:{color}">{value}</p>'
            f'<p style="margin:0 0 8px 0;font-size:0.75rem;color:#3D4E6B;line-height:1.4">{note}</p>'
            f'{haz_html}'
            f'</div>',
            unsafe_allow_html=True,
        )

st.divider()
st.markdown(
    "<p style='color:#6B7A99;font-size:0.85rem'>"
    "This dataset is a log of approach <em>events</em> — the same object may appear multiple times "
    "across different passes. Danger scores are illustrative composites, not official NASA metrics."
    "</p>",
    unsafe_allow_html=True,
)
st.caption("Source: NASA NeoWs API · Dataset covers approaches to 2021")
