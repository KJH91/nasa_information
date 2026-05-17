import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import plotly.express as px
import streamlit as st

from utils.data import ORBIT_COLORS, ORBIT_LABELS, get_summary_stats, load_data
from utils.styles import chart_defaults, label_badge

st.markdown(label_badge("2,000 asteroids · JPL SBDB"), unsafe_allow_html=True)
st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
st.markdown("# Asteroid Dashboard")
st.markdown(
    "<p style='color:#6B7A99;font-size:0.95rem;margin-top:0'>Charts and statistics — "
    "with plain-English context for every number.</p>",
    unsafe_allow_html=True,
)
st.divider()

df = load_data()
stats = get_summary_stats()


def apply_chart(fig, height=320):
    d = chart_defaults(height)
    fig.update_layout(**d)
    return fig


st.markdown("### Orbit & hazard overview")
r1c1, r1c2, r1c3 = st.columns(3, gap="medium")

with r1c1:
    st.markdown("**Asteroid types by orbit**")
    orbit_counts = stats["orbit_counts"]
    fig = px.bar(
        x=[ORBIT_LABELS.get(k, k) for k in orbit_counts],
        y=list(orbit_counts.values()),
        color=[ORBIT_LABELS.get(k, k) for k in orbit_counts],
        color_discrete_map={ORBIT_LABELS[k]: ORBIT_COLORS[k] for k in ORBIT_COLORS},
        labels={"x": "Orbit type", "y": "Count", "color": "Type"},
        text=list(orbit_counts.values()),
    )
    fig.update_traces(textposition="outside", textfont_size=13)
    fig.update_layout(showlegend=False)
    st.plotly_chart(apply_chart(fig), use_container_width=True)
    st.caption("Apollo asteroids dominate because they're most likely to be found on close-approach surveys.")

with r1c2:
    st.markdown("**Hazardous vs non-hazardous**")
    fig = px.pie(
        names=["Potentially Hazardous", "Not Hazardous"],
        values=[stats["hazardous_count"], stats["total"] - stats["hazardous_count"]],
        color_discrete_sequence=["#FF3355", "#22AA66"], hole=0.55,
    )
    fig.update_traces(textinfo="percent+label", textfont_size=12)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", font_color="#E8EAF0",
        legend=dict(orientation="h", y=-0.2), margin=dict(t=10, b=40), height=320,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Only ~27% meet both criteria: close orbital approach AND size >140 m.")

with r1c3:
    st.markdown("**Orbit certainty**")
    uncertainty = df["orbit_uncertainty"].value_counts().sort_index()
    fig = px.bar(
        x=[f"Level {i}" for i in uncertainty.index],
        y=uncertainty.values,
        color=uncertainty.index.astype(str),
        color_discrete_sequence=["#22AA66", "#FFAA33", "#FF5555", "#FF0000"],
        labels={"x": "Uncertainty", "y": "Count"},
        text=uncertainty.values,
    )
    fig.update_traces(textposition="outside", textfont_size=13)
    fig.update_layout(showlegend=False)
    st.plotly_chart(apply_chart(fig), use_container_width=True)
    st.caption("Level 0 = best possible orbit precision. Nearly all asteroids here are extremely well-characterised.")

st.divider()
st.markdown("### Size Distribution")
st.markdown(
    "Sizes span from the width of a house to larger than a small country. "
    "This chart uses a **log scale** because the range is so vast (82 m to 87 km)."
)
r2c1, r2c2 = st.columns([2, 1], gap="large")

with r2c1:
    diams = df["diameter_max_m"].dropna()
    fig = px.histogram(
        x=np.log10(diams), nbins=50, color_discrete_sequence=["#4488FF"],
        labels={"x": "Max diameter", "y": "Number of asteroids"},
    )
    fig.update_xaxes(tickvals=[2, 3, 4, 4.5, 5], ticktext=["100 m", "1 km", "10 km", "~30 km", "100 km"])
    fig.update_traces(marker_line_color="#2A5599", marker_line_width=0.5)
    st.plotly_chart(apply_chart(fig, height=300), use_container_width=True)

with r2c2:
    st.markdown("#### Key Size Stats")
    d = stats["diameter"]
    for label, value, note in [
        ("Smallest", f"{d['min_m']:.0f} m",           "≈ size of a house"),
        ("Median",   f"{d['median_max_m']:.0f} m",    "≈ size of a small town"),
        ("Average",  f"{d['avg_max_m'] / 1000:.1f} km", "≈ size of a city"),
        ("Largest",  f"{d['max_m'] / 1000:.0f} km",   "1036 Ganymed"),
    ]:
        st.metric(label, value, delta=note, delta_color="off")

st.divider()
st.markdown("### Brightness & Orbital Shape")
r3c1, r3c2 = st.columns(2, gap="large")

with r3c1:
    st.markdown("**Absolute Magnitude (H) — a proxy for size**")
    fig = px.histogram(
        df, x="magnitude", nbins=40, color_discrete_sequence=["#FF6B35"],
        labels={"magnitude": "Absolute Magnitude (H)", "count": "Number of asteroids"},
    )
    fig.add_vline(x=stats["magnitude"]["avg"], line_dash="dash", line_color="#FFEE44",
                  annotation_text=f"Average: {stats['magnitude']['avg']:.1f}", annotation_font_color="#FFEE44")
    st.plotly_chart(apply_chart(fig), use_container_width=True)
    with st.expander("What is Absolute Magnitude?"):
        st.markdown("""
        **Lower H = larger / brighter asteroid.**
        - H < 18 → > 1 km — capable of global effects
        - H 18–22 → 140 m to 1 km — regional devastation
        - H > 22 → < 140 m — local impact hazard
        """)

with r3c2:
    st.markdown("**Orbital eccentricity — how 'stretched' is the orbit?**")
    fig = px.histogram(
        df, x="eccentricity", nbins=40, color_discrete_sequence=["#44FFAA"],
        labels={"eccentricity": "Eccentricity", "count": "Number of asteroids"},
    )
    fig.add_vline(x=df["eccentricity"].mean(), line_dash="dash", line_color="#FFEE44",
                  annotation_text=f"Average: {df['eccentricity'].mean():.2f}", annotation_font_color="#FFEE44")
    st.plotly_chart(apply_chart(fig), use_container_width=True)
    with st.expander("What is Eccentricity?"):
        st.markdown("""
        - **0** = perfect circle
        - **0.5** = noticeably oval
        - **Close to 1** = very elongated comet-like path

        Average here is ~0.46 — these asteroids swing close to the Sun then back out past Earth.
        """)

st.divider()
st.markdown("### Notable Asteroids")
r4c1, r4c2 = st.columns(2, gap="large")

with r4c1:
    st.markdown("**Top 10 largest by diameter**")
    top10 = df.nlargest(10, "diameter_max_m")[["name", "diameter_max_m", "orbit_class_type"]].copy()
    top10["diameter_km"] = top10["diameter_max_m"] / 1000
    top10["label"] = top10["name"].str.split("(").str[0].str.strip()
    fig = px.bar(
        top10.sort_values("diameter_km"), x="diameter_km", y="label", orientation="h",
        color="orbit_class_type", color_discrete_map=ORBIT_COLORS,
        labels={"diameter_km": "Max diameter (km)", "label": "", "orbit_class_type": "Orbit type"},
        text=top10.sort_values("diameter_km")["diameter_km"].apply(lambda v: f"{v:.0f} km"),
    )
    fig.update_traces(textposition="outside")
    st.plotly_chart(apply_chart(fig, height=350), use_container_width=True)

with r4c2:
    st.markdown("**Closest orbital approaches to Earth**")
    top_close = df.nsmallest(10, "min_orbit_intersection")[
        ["name", "min_orbit_intersection", "potentially_hazardous"]
    ].copy()
    top_close["approach_AU"] = top_close["min_orbit_intersection"].astype(float)
    top_close["label"] = top_close["name"].str.split("(").str[0].str.strip()
    fig = px.bar(
        top_close.sort_values("approach_AU", ascending=False),
        x="approach_AU", y="label", orientation="h",
        color="potentially_hazardous",
        color_discrete_map={True: "#FF3355", False: "#22AA66"},
        labels={"approach_AU": "Min orbital distance (AU)", "label": "", "potentially_hazardous": "Hazardous?"},
        text=top_close.sort_values("approach_AU", ascending=False)["approach_AU"].apply(lambda v: f"{v:.5f} AU"),
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(legend=dict(title=""))
    st.plotly_chart(apply_chart(fig, height=350), use_container_width=True)

st.divider()
st.markdown("### How Well Do We Know These Asteroids?")
r5c1, r5c2 = st.columns([2, 1], gap="large")

with r5c1:
    arc_years = df["data_arc_days"].dropna() / 365.25
    fig = px.histogram(
        x=arc_years, nbins=40, color_discrete_sequence=["#CC88FF"],
        labels={"x": "Observation arc (years)", "y": "Number of asteroids"},
    )
    fig.add_vline(x=arc_years.mean(), line_dash="dash", line_color="#FFEE44",
                  annotation_text=f"Average: {arc_years.mean():.0f} yrs", annotation_font_color="#FFEE44")
    st.plotly_chart(apply_chart(fig), use_container_width=True)

with r5c2:
    avg_yrs = stats["avg_arc_days"] / 365
    st.markdown(f"""
    #### The Short Version
    We've observed these asteroids for an average of **{avg_yrs:.0f} years** each.
    Nearly all 2,000 have an orbit uncertainty of **0** — the best possible score.
    Scientists can confidently say there's no known impact threat because they know
    these orbits extremely well.
    """)

st.caption("Data: NASA NeoWs API and JPL SBDB.")
