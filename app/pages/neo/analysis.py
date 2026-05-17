import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.neo_data import get_neo_stats, load_neo
from utils.styles import chart_defaults, label_badge

st.markdown(label_badge("90,836 approach events"), unsafe_allow_html=True)
st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
st.markdown("# Speed & Danger Analysis")
st.markdown(
    "<p style='color:#6B7A99;font-size:0.95rem;margin-top:0'>"
    "How size, speed, and proximity combine — and which objects score highest on all three."
    "</p>",
    unsafe_allow_html=True,
)
st.divider()

df = load_neo()
stats = get_neo_stats()


def apply_chart(fig, height=420):
    fig.update_layout(**chart_defaults(height))
    return fig


# ── Scatter: velocity vs miss distance ────────────────────────────────────────
st.markdown("### The Big Picture: Speed vs Distance")
st.markdown(
    "Each dot is one close approach. Colour shows hazard status. "
    "Size shows the object's estimated diameter. The **bottom-left corner is the danger zone** — "
    "fast, close, and potentially large."
)

with st.sidebar:
    st.markdown("## ⚙️ Chart Controls")
    sample_size = st.slider("Points to plot (max for scatter)", 1000, 20000, 5000, 1000,
                            help="More points = richer picture but slower render")
    log_x = st.checkbox("Log scale for miss distance", value=True)
    log_y = st.checkbox("Log scale for velocity", value=False)
    show_moon_line = st.checkbox("Show Moon distance line", value=True)

plot_df = df.sample(n=min(sample_size, len(df)), random_state=42)

fig = px.scatter(
    plot_df,
    x="miss_distance",
    y="relative_velocity",
    color="hazardous",
    color_discrete_map={True: "#FF3355", False: "#4488FF"},
    size="est_diameter_max",
    size_max=20,
    opacity=0.55,
    log_x=log_x,
    log_y=log_y,
    labels={
        "miss_distance": "Miss Distance (km)",
        "relative_velocity": "Speed (km/h)",
        "hazardous": "Hazardous?",
        "est_diameter_max": "Max Diameter (km)",
    },
    hover_data={"name": True, "est_diameter_max": ":.4f", "danger_score": ":.4f"},
    custom_data=["name", "est_diameter_max", "danger_score"],
)
fig.update_traces(
    hovertemplate="<b>%{customdata[0]}</b><br>"
                  "Miss: %{x:,.0f} km<br>"
                  "Speed: %{y:,.0f} km/h<br>"
                  "Size: %{customdata[1]:.4f} km<br>"
                  "Danger: %{customdata[2]:.4f}<extra></extra>"
)

if show_moon_line:
    fig.add_vline(
        x=384400, line_dash="dot", line_color="#AADDFF", line_width=1.5,
        annotation_text="Moon's distance (384,400 km)",
        annotation_font_color="#AADDFF", annotation_font_size=11,
    )
fig.add_vline(
    x=35786, line_dash="dot", line_color="#88AAFF", line_width=1,
    annotation_text="Geostationary orbit", annotation_font_color="#88AAFF",
    annotation_font_size=10, annotation_position="bottom right",
)

apply_chart(fig, height=480)
st.plotly_chart(fig, use_container_width=True)
st.caption(
    f"Showing {len(plot_df):,} of {len(df):,} approach events. "
    "Red = potentially hazardous; blue = not hazardous. Dot size = estimated diameter."
)

st.divider()

# ── Danger score leaderboard ──────────────────────────────────────────────────
st.markdown("### 🏆 Danger Score Leaderboard")
st.markdown("""
The **danger score** is an illustrative composite metric — not an official NASA rating.
It combines three factors:

| Factor | Weight | Logic |
|--------|--------|-------|
| Size (est. max diameter) | 40% | Bigger = more damaging |
| Speed (relative velocity) | 30% | Faster = more kinetic energy |
| Proximity (miss distance) | 30% | Closer = more concerning |

A score of 1.0 would be the theoretical worst case. No real object scores above ~0.7 here.
""")

top_danger = df.nlargest(20, "danger_score")[
    ["name", "danger_score", "hazardous", "est_diameter_max",
     "relative_velocity", "miss_distance"]
].copy()
top_danger["label"] = top_danger["name"].str[:30]
top_danger["haz_label"] = top_danger["hazardous"].map({True: "⚠️ Hazardous", False: "✅ Safe"})
top_danger["miss_ld"] = (top_danger["miss_distance"] / 384400).round(3)

fig2 = px.bar(
    top_danger.sort_values("danger_score"),
    x="danger_score",
    y="label",
    orientation="h",
    color="hazardous",
    color_discrete_map={True: "#FF3355", False: "#4488FF"},
    labels={"danger_score": "Danger Score (0–1)", "label": "", "hazardous": "Hazardous?"},
    text=top_danger.sort_values("danger_score")["danger_score"].apply(lambda v: f"{v:.4f}"),
    hover_data={"est_diameter_max": ":.4f", "relative_velocity": ":,.0f", "miss_ld": ":.3f"},
)
fig2.update_traces(textposition="outside")
fig2.update_layout(showlegend=True, legend=dict(title=""))
apply_chart(fig2, height=520)
st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── Size vs velocity scatter ──────────────────────────────────────────────────
st.markdown("### Does Size Correlate With Speed?")
st.markdown(
    "Intuitively you might expect larger objects to move slower — but orbital mechanics "
    "don't work that way. An asteroid's speed at Earth approach depends on its orbit, not its mass."
)

plot_df2 = df[df["est_diameter_max"] > 0].sample(n=min(5000, len(df)), random_state=7)
fig3 = px.scatter(
    plot_df2,
    x="est_diameter_max",
    y="relative_velocity",
    color="hazardous",
    color_discrete_map={True: "#FF3355", False: "#4488FF"},
    opacity=0.5,
    log_x=True,
    labels={
        "est_diameter_max": "Max Diameter (km, log scale)",
        "relative_velocity": "Speed (km/h)",
        "hazardous": "Hazardous?",
    },
)
apply_chart(fig3)
st.plotly_chart(fig3, use_container_width=True)
st.caption(
    "The scatter shows almost no correlation — size and speed are largely independent. "
    "A tiny fast-moving rock can be just as dangerous as a slow large one."
)

st.divider()

# ── Miss distance histogram by hazard ─────────────────────────────────────────
st.markdown("### Do Hazardous Objects Come Closer?")

fig4 = px.histogram(
    df,
    x="miss_distance",
    color="hazardous",
    color_discrete_map={True: "#FF3355", False: "#4488FF"},
    barmode="overlay",
    nbins=60,
    opacity=0.7,
    labels={"miss_distance": "Miss Distance (km)", "count": "Approaches", "hazardous": "Hazardous?"},
)
fig4.add_vline(
    x=384400, line_dash="dot", line_color="#AADDFF",
    annotation_text="Moon", annotation_font_color="#AADDFF",
)
apply_chart(fig4, height=350)
st.plotly_chart(fig4, use_container_width=True)

with st.expander("What does this tell us?"):
    st.markdown("""
    Hazardous objects (red) are spread across the full range of miss distances — they're not
    necessarily the ones coming closest. That's because the **hazardous** classification is based
    on orbital path intersection distance (MOID), not the actual miss distance of a single event.

    An object can be "hazardous" because its orbit *could* bring it very close in future passes,
    even if this particular event was a comfortable distance away.

    The closest actual passes (bottom left) contain both hazardous and non-hazardous objects —
    because a small non-hazardous rock skimming past matters less than a large one doing the same.
    """)

st.caption("Danger score is illustrative only — it is not an official NASA metric.")
