import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from utils.data import ORBIT_COLORS, ORBIT_LABELS, get_orbit_points, load_data


st.markdown("# 🌌 3D Orbital Viewer")
st.markdown(
    "Real orbital paths computed from NASA Keplerian elements — each ellipse shows exactly how "
    "that asteroid travels around the Sun. Rotate, zoom, and pan freely."
)
st.divider()

df = load_data()

# ── Sidebar controls ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎛️ Controls")

    orbit_types = sorted(df["orbit_class_type"].dropna().unique().tolist())
    selected_types = st.multiselect(
        "Orbit types to show",
        options=orbit_types,
        default=orbit_types,
        format_func=lambda k: ORBIT_LABELS.get(k, k),
    )

    show_hazardous_only = st.checkbox("Show potentially hazardous only", value=False)
    show_earth = st.checkbox("Show Earth's orbit", value=True)
    show_mars = st.checkbox("Show Mars's orbit", value=False)

    max_asteroids = st.slider(
        "Max asteroids to plot",
        min_value=20,
        max_value=500,
        value=150,
        step=10,
        help="Fewer = faster rendering. The largest asteroids are shown first.",
    )

    color_by = st.radio(
        "Colour orbits by",
        ["Orbit type", "Hazard status", "Size (diameter)"],
    )

    orbit_opacity = st.slider("Orbit line opacity", 0.1, 1.0, 0.6, 0.05)

    st.markdown("---")
    st.markdown("""
    **How to navigate:**
    - 🖱️ **Left-drag** — rotate
    - 🖱️ **Right-drag** — pan
    - 🖱️ **Scroll** — zoom
    - 🖱️ **Double-click** — reset view
    """)

# ── Filter dataset ────────────────────────────────────────────────────────────
plot_df = df.copy()
if selected_types:
    plot_df = plot_df[plot_df["orbit_class_type"].isin(selected_types)]
if show_hazardous_only:
    plot_df = plot_df[plot_df["potentially_hazardous"] == True]

# Sort by size descending so the most interesting ones are prioritised
plot_df = plot_df.sort_values("diameter_max_m", ascending=False).head(max_asteroids)

# ── Build figure ──────────────────────────────────────────────────────────────
fig = go.Figure()

# Sun
fig.add_trace(go.Scatter3d(
    x=[0], y=[0], z=[0],
    mode="markers+text",
    marker=dict(size=12, color="#FFD700", symbol="circle",
                line=dict(color="#FFA500", width=2)),
    text=["☀️ Sun"],
    textposition="top center",
    textfont=dict(color="#FFD700", size=12),
    name="Sun",
    showlegend=True,
))


def planet_orbit(a, e=0.0, color="#FFFFFF", name="Planet", n=200, dash="dash", width=1):
    """Add a planet's orbital ellipse (in the ecliptic plane, i≈0)."""
    theta = np.linspace(0, 2 * np.pi, n)
    r = a * (1 - e**2) / (1 + e * np.cos(theta))
    x = r * np.cos(theta)
    y = r * np.sin(theta)
    z = np.zeros(n)
    return go.Scatter3d(
        x=x, y=y, z=z,
        mode="lines",
        line=dict(color=color, width=width, dash=dash),
        name=name,
        showlegend=True,
        hoverinfo="skip",
    )


if show_earth:
    fig.add_trace(planet_orbit(1.0, e=0.0167, color="#4488FF", name="Earth's orbit", width=2))
if show_mars:
    fig.add_trace(planet_orbit(1.524, e=0.0934, color="#FF6633", name="Mars's orbit", width=2))

# ── Plot asteroid orbits ───────────────────────────────────────────────────────
added = 0
legend_types_shown: set = set()

for _, row in plot_df.iterrows():
    x, y, z = get_orbit_points(
        a=row.get("semi_major_axis"),
        e=row.get("eccentricity"),
        i=row.get("inclination"),
        omega_node=row.get("ascending_node_longitude"),
        omega_peri=row.get("perihelion_argument"),
    )
    if x is None:
        continue

    otype = str(row.get("orbit_class_type", ""))
    is_hazardous = bool(row.get("potentially_hazardous", False))
    diam = row.get("diameter_max_m", 0) or 0

    if color_by == "Orbit type":
        color = ORBIT_COLORS.get(otype, "#888888")
        legend_group = ORBIT_LABELS.get(otype, otype)
        show_in_legend = otype not in legend_types_shown
        legend_types_shown.add(otype)
    elif color_by == "Hazard status":
        color = "#FF3355" if is_hazardous else "#22AA66"
        legend_group = "⚠️ Hazardous" if is_hazardous else "✅ Not Hazardous"
        key = "haz" if is_hazardous else "safe"
        show_in_legend = key not in legend_types_shown
        legend_types_shown.add(key)
    else:
        # Colour by size: blue (small) → orange (large)
        max_d = plot_df["diameter_max_m"].max() or 1
        t = min(diam / max_d, 1.0)
        r_c = int(68 + (255 - 68) * t)
        g_c = int(136 + (107 - 136) * t)
        b_c = int(255 + (53 - 255) * t)
        color = f"rgb({r_c},{g_c},{b_c})"
        legend_group = "Asteroid"
        show_in_legend = "size" not in legend_types_shown
        legend_types_shown.add("size")

    name_str = str(row.get("name", "Unknown"))
    diam_str = f"{diam / 1000:.1f} km" if diam >= 1000 else f"{diam:.0f} m"

    fig.add_trace(go.Scatter3d(
        x=np.append(x, x[0]),
        y=np.append(y, y[0]),
        z=np.append(z, z[0]),
        mode="lines",
        line=dict(color=color, width=1.5),
        opacity=orbit_opacity,
        name=legend_group,
        legendgroup=legend_group,
        showlegend=show_in_legend,
        hovertemplate=(
            f"<b>{name_str}</b><br>"
            f"Type: {ORBIT_LABELS.get(otype, otype)}<br>"
            f"Size: {diam_str}<br>"
            f"{'⚠️ Potentially Hazardous' if is_hazardous else '✅ Not Hazardous'}"
            "<extra></extra>"
        ),
    ))
    added += 1

# ── Layout ────────────────────────────────────────────────────────────────────
fig.update_layout(
    paper_bgcolor="#0A0E1A",
    scene=dict(
        bgcolor="#0A0E1A",
        xaxis=dict(
            title=dict(text="X (AU)", font=dict(color="#8899BB")),
            gridcolor="#1A2340", zerolinecolor="#2A3560",
            tickfont=dict(color="#8899BB"),
            backgroundcolor="#0A0E1A",
        ),
        yaxis=dict(
            title=dict(text="Y (AU)", font=dict(color="#8899BB")),
            gridcolor="#1A2340", zerolinecolor="#2A3560",
            tickfont=dict(color="#8899BB"),
            backgroundcolor="#0A0E1A",
        ),
        zaxis=dict(
            title=dict(text="Z (AU)", font=dict(color="#8899BB")),
            gridcolor="#1A2340", zerolinecolor="#2A3560",
            tickfont=dict(color="#8899BB"),
            backgroundcolor="#0A0E1A",
        ),
        camera=dict(eye=dict(x=1.5, y=1.5, z=0.8)),
        aspectmode="cube",
    ),
    legend=dict(
        font=dict(color="#E8EAF0", size=12),
        bgcolor="rgba(15,22,41,0.8)",
        bordercolor="#2A3560",
        borderwidth=1,
        x=0.01,
        y=0.99,
    ),
    margin=dict(t=10, b=10, l=0, r=0),
    height=650,
    font_color="#E8EAF0",
)

st.plotly_chart(fig, use_container_width=True)
st.caption(f"Showing {added} of {len(plot_df)} selected asteroids. All distances in AU (1 AU = 150 million km).")

st.divider()

# ── Explainer ─────────────────────────────────────────────────────────────────
st.markdown("### Understanding What You're Seeing")

ec1, ec2, ec3 = st.columns(3)
with ec1:
    st.markdown("""
    **What are the ellipses?**

    Each coloured line is the complete orbital path of one asteroid around the Sun (the gold dot
    at the centre). These aren't approximations — they're computed directly from NASA's precise
    Keplerian orbital elements stored in the data.
    """)
with ec2:
    st.markdown("""
    **Why are some orbits tilted?**

    Earth orbits on a flat plane (the *ecliptic*). Many asteroids have *inclination* — their orbits
    are tilted at an angle to ours. That tilt is part of why most close approaches are still misses:
    even when orbital paths cross on paper, the asteroid may be above or below Earth's plane at that moment.
    """)
with ec3:
    st.markdown("""
    **Why do some orbits look very elongated?**

    High *eccentricity* creates a stretched, comet-like orbit. An asteroid with eccentricity of 0.9
    might spend years far beyond Mars, then swing rapidly close to the Sun (and potentially past Earth)
    before heading back out. This is why we track them over decades.
    """)

st.markdown("""
**About the distances:**
The axes are in **Astronomical Units (AU)**. 1 AU = 150 million km = the distance from Earth to the Sun.
Earth's orbit is the blue circle at radius 1.0 AU. Any asteroid orbit that crosses that circle is an
Earth-crosser — but remember, a crossing *orbit* doesn't mean a crossing *path* at the same time.
""")
