import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from utils.star_data import SPECTRAL_COLORS, STAR_TYPE_COLORS, STAR_TYPES, load_stars
from utils.styles import chart_defaults, label_badge

st.markdown(label_badge("Hertzsprung-Russell Diagram"), unsafe_allow_html=True)
st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
st.markdown("# HR Diagram")
st.markdown(
    "<p style='color:#6B7A99;font-size:0.95rem;margin-top:0'>"
    "The most important chart in stellar astronomy — every star's temperature plotted against "
    "its luminosity. The patterns reveal the entire lifecycle of stars."
    "</p>",
    unsafe_allow_html=True,
)
st.divider()

df = load_stars()

# ── Sidebar controls ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Controls")

    colour_by = st.radio(
        "Colour points by",
        ["Star type", "Spectral class"],
        help="Star type = classification (Brown Dwarf → Hypergiant). Spectral class = temperature band (O→M).",
    )

    show_types = st.multiselect(
        "Filter star types",
        options=list(STAR_TYPES.values()),
        default=list(STAR_TYPES.values()),
    )

    point_size = st.slider("Point size", 4, 20, 9)
    show_sun = st.checkbox("Mark the Sun's position", value=True)
    show_regions = st.checkbox("Show region labels", value=True)

    st.markdown("---")
    st.markdown("""
    **Reading the diagram:**
    - **X-axis** runs hot→cool (right to left — reversed by convention)
    - **Y-axis** is luminosity on a log scale
    - **Main Sequence** = diagonal band, top-left to bottom-right
    - **Giants/Supergiants** = upper right
    - **White Dwarfs** = lower left
    """)

# ── Filter ─────────────────────────────────────────────────────────────────────
plot_df = df[df["Type_Label"].isin(show_types)].copy()
plot_df["log_L"] = np.log10(plot_df["L"].clip(lower=1e-6))

if plot_df.empty:
    st.info("Select at least one star type from the sidebar.")
    st.stop()

# ── Build figure ───────────────────────────────────────────────────────────────
fig = go.Figure()

if colour_by == "Star type":
    for type_id, type_name in STAR_TYPES.items():
        if type_name not in show_types:
            continue
        subset = plot_df[plot_df["Type"] == type_id]
        if subset.empty:
            continue
        color = STAR_TYPE_COLORS[type_id]
        fig.add_trace(go.Scatter(
            x=subset["Temperature"],
            y=subset["log_L"],
            mode="markers",
            name=type_name,
            marker=dict(
                color=color,
                size=point_size,
                opacity=0.85,
                line=dict(color="rgba(0,0,0,0.3)", width=0.5),
            ),
            hovertemplate=(
                f"<b>{type_name}</b><br>"
                "Temp: %{x:,.0f} K<br>"
                "Luminosity: 10^%{y:.2f} L☉<br>"
                "Spectral: %{customdata[0]}<br>"
                "Radius: %{customdata[1]:.2f} R☉<br>"
                "Abs Mag: %{customdata[2]:.2f}"
                "<extra></extra>"
            ),
            customdata=subset[["Spectral_Class", "R", "A_M"]].values,
        ))
else:
    for cls in ["O", "B", "A", "F", "G", "K", "M"]:
        subset = plot_df[plot_df["Spectral_Class"] == cls]
        if subset.empty:
            continue
        color = SPECTRAL_COLORS.get(cls, "#888")
        fig.add_trace(go.Scatter(
            x=subset["Temperature"],
            y=subset["log_L"],
            mode="markers",
            name=f"Class {cls}",
            marker=dict(
                color=color,
                size=point_size,
                opacity=0.85,
                line=dict(color="rgba(0,0,0,0.3)", width=0.5),
            ),
            hovertemplate=(
                f"<b>Class {cls}</b><br>"
                "Temp: %{x:,.0f} K<br>"
                "Luminosity: 10^%{y:.2f} L☉<br>"
                "Type: %{customdata[0]}<br>"
                "Radius: %{customdata[1]:.2f} R☉"
                "<extra></extra>"
            ),
            customdata=subset[["Type_Label", "R"]].values,
        ))

# Sun reference marker
if show_sun:
    fig.add_trace(go.Scatter(
        x=[5778], y=[0],
        mode="markers+text",
        name="Our Sun",
        marker=dict(
            symbol="star",
            size=16,
            color="#FDE68A",
            line=dict(color="#FBBF24", width=1.5),
        ),
        text=["☀ Sun"],
        textposition="top right",
        textfont=dict(color="#FBBF24", size=11),
        hovertemplate="<b>Our Sun</b><br>5,778 K · 1 L☉<extra></extra>",
    ))

# Region annotation boxes
if show_regions:
    annotations = [
        dict(x=30000, y=4.5,  text="Hypergiants", showarrow=False,
             font=dict(color="#60A5FA", size=11), bgcolor="rgba(12,17,32,0.7)"),
        dict(x=5000,  y=3.2,  text="Supergiants", showarrow=False,
             font=dict(color="#F97316", size=11), bgcolor="rgba(12,17,32,0.7)"),
        dict(x=4000,  y=1.5,  text="Main Sequence", showarrow=False,
             font=dict(color="#FBBF24", size=11), bgcolor="rgba(12,17,32,0.7)"),
        dict(x=25000, y=-2.5, text="White Dwarfs", showarrow=False,
             font=dict(color="#CBD5E1", size=11), bgcolor="rgba(12,17,32,0.7)"),
        dict(x=3500,  y=-1.5, text="Red/Brown\nDwarfs", showarrow=False,
             font=dict(color="#EF4444", size=11), bgcolor="rgba(12,17,32,0.7)"),
    ]
    fig.update_layout(annotations=annotations)

# Layout
layout = chart_defaults(600)
layout.update(
    xaxis=dict(
        **layout["xaxis"],
        title="Surface Temperature (K) →  hot                                              cool  ←",
        autorange="reversed",
        type="log",
        tickvals=[2000, 3000, 5000, 7500, 10000, 20000, 40000],
        ticktext=["2,000", "3,000", "5,000", "7,500", "10,000", "20,000", "40,000"],
    ),
    yaxis=dict(
        **layout["yaxis"],
        title="Luminosity (log₁₀ L/L☉)  →  dim                       bright  ←",
    ),
    legend=dict(
        **layout["legend"],
        x=1.01, y=1, xanchor="left",
        bordercolor="#1A2640",
    ),
    margin=dict(t=30, b=60, l=60, r=160),
)
fig.update_layout(**layout)

st.plotly_chart(fig, use_container_width=True)
st.caption(
    f"Showing {len(plot_df)} of {len(df)} stars. "
    "Hover over any point for full details. Toggle star types in the sidebar."
)

st.divider()

# ── Explainer ──────────────────────────────────────────────────────────────────
st.markdown("### How to read this diagram")

c1, c2, c3 = st.columns(3, gap="large")
with c1:
    st.markdown(
        "**The Main Sequence**\n\n"
        "The diagonal band running from top-left to bottom-right is the Main Sequence — "
        "where stars spend most of their lives steadily burning hydrogen. "
        "Our Sun sits near the middle. Hotter, more massive stars are top-left; "
        "cool, dim red dwarfs are bottom-right."
    )
with c2:
    st.markdown(
        "**Giants & Supergiants**\n\n"
        "Stars in the upper-right are luminous but cool — they're enormous. "
        "Their large surface area radiates a lot of light despite the lower temperature. "
        "These are stars that have left the main sequence and expanded dramatically "
        "in the later stages of their lives."
    )
with c3:
    st.markdown(
        "**White Dwarfs**\n\n"
        "The cluster in the lower-left are white dwarfs — stellar remnants that are "
        "hot (hence blue-white) but very dim because they're only about the size of Earth. "
        "They're not fusing fuel; they're simply radiating residual heat away over billions of years."
    )
