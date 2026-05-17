import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pandas as pd
import streamlit as st

from utils.data import ORBIT_COLORS, ORBIT_LABELS, load_data, parse_close_approaches
from utils.ollama_client import generate, is_available, OLLAMA_MODEL


st.markdown("# 🔭 Asteroid Explorer")
st.markdown("Search and filter all 2,000 asteroids. Select one to see its full profile.")
st.divider()

df = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔍 Filters")

    search = st.text_input("Search by name", placeholder="e.g. Ganymed, 1620, Eros")

    orbit_options = ["All"] + sorted(df["orbit_class_type"].dropna().unique().tolist())
    selected_orbit = st.selectbox("Orbit type", orbit_options)

    hazard_options = ["All", "Potentially Hazardous only", "Non-hazardous only"]
    selected_hazard = st.selectbox("Hazard status", hazard_options)

    diam_min = float(df["diameter_max_m"].min())
    diam_max = float(df["diameter_max_m"].max())
    size_range = st.slider(
        "Max diameter range (metres)",
        min_value=diam_min,
        max_value=diam_max,
        value=(diam_min, diam_max),
        format="%.0f m",
    )

    sort_col_map = {
        "Name (A→Z)": ("name", True),
        "Size (largest first)": ("diameter_max_m", False),
        "Size (smallest first)": ("diameter_max_m", True),
        "Brightness (H, lowest first)": ("magnitude", True),
        "Closest orbital approach": ("min_orbit_intersection", True),
        "Longest observation arc": ("data_arc_days", False),
    }
    sort_choice = st.selectbox("Sort by", list(sort_col_map.keys()))

    st.markdown("---")
    st.caption(f"Model: `{OLLAMA_MODEL}`")
    if is_available():
        st.success("AI ready")
    else:
        st.warning("AI offline — start Ollama locally")

# ── Apply filters ─────────────────────────────────────────────────────────────
filtered = df.copy()

if search:
    mask = filtered["name"].str.contains(search, case=False, na=False)
    filtered = filtered[mask]

if selected_orbit != "All":
    filtered = filtered[filtered["orbit_class_type"] == selected_orbit]

if selected_hazard == "Potentially Hazardous only":
    filtered = filtered[filtered["potentially_hazardous"] == True]
elif selected_hazard == "Non-hazardous only":
    filtered = filtered[filtered["potentially_hazardous"] == False]

filtered = filtered[
    (filtered["diameter_max_m"] >= size_range[0]) &
    (filtered["diameter_max_m"] <= size_range[1])
]

sort_col, sort_asc = sort_col_map[sort_choice]
filtered = filtered.sort_values(sort_col, ascending=sort_asc, na_position="last")

# ── Results table ─────────────────────────────────────────────────────────────
st.markdown(f"### {len(filtered):,} asteroids found")

if filtered.empty:
    st.info("No asteroids match your filters. Try widening the search.")
    st.stop()

display_df = filtered[[
    "name", "orbit_class_type", "potentially_hazardous",
    "diameter_max_m", "magnitude", "min_orbit_intersection",
    "data_arc_days",
]].copy()

display_df.columns = [
    "Name", "Orbit Type", "Hazardous?",
    "Max Diameter (m)", "Magnitude (H)", "Min Orbit Distance (AU)",
    "Observation Arc (days)",
]
display_df["Orbit Type"] = display_df["Orbit Type"].map(ORBIT_LABELS).fillna(display_df["Orbit Type"])
display_df["Hazardous?"] = display_df["Hazardous?"].map({True: "⚠️ Yes", False: "✅ No"})
display_df["Max Diameter (m)"] = display_df["Max Diameter (m)"].round(0)
display_df["Magnitude (H)"] = display_df["Magnitude (H)"].round(2)
display_df["Min Orbit Distance (AU)"] = display_df["Min Orbit Distance (AU)"].apply(
    lambda v: f"{v:.6f}" if pd.notna(v) else "—"
)

event = st.dataframe(
    display_df.reset_index(drop=True),
    use_container_width=True,
    height=380,
    on_select="rerun",
    selection_mode="single-row",
)

# ── Asteroid detail panel ─────────────────────────────────────────────────────
selected_rows = event.selection.rows if hasattr(event, "selection") else []

if not selected_rows:
    st.info("👆 Click any row above to see that asteroid's full profile.")
    st.stop()

selected_idx = selected_rows[0]
asteroid = filtered.iloc[selected_idx]

st.divider()
st.markdown(f"## ☄️ {asteroid['name']}")

hazard_color = "#FF3355" if asteroid["potentially_hazardous"] else "#22AA66"
hazard_label = "⚠️ Potentially Hazardous" if asteroid["potentially_hazardous"] else "✅ Not Hazardous"
orbit_label = ORBIT_LABELS.get(asteroid["orbit_class_type"], asteroid["orbit_class_type"])
orbit_color = ORBIT_COLORS.get(asteroid["orbit_class_type"], "#888888")

st.markdown(
    f'<span style="background:{hazard_color};color:white;padding:4px 12px;border-radius:20px;font-size:0.85rem;font-weight:600">{hazard_label}</span> '
    f'<span style="background:{orbit_color};color:white;padding:4px 12px;border-radius:20px;font-size:0.85rem;font-weight:600;margin-left:8px">{orbit_label}</span>',
    unsafe_allow_html=True,
)
st.markdown("<br>", unsafe_allow_html=True)

# Stats grid
d1, d2, d3, d4 = st.columns(4)
with d1:
    diam_min = asteroid.get("diameter_min_m", None)
    diam_max = asteroid.get("diameter_max_m", None)
    if pd.notna(diam_max):
        if diam_max >= 1000:
            st.metric("Max Diameter", f"{diam_max / 1000:.1f} km")
        else:
            st.metric("Max Diameter", f"{diam_max:.0f} m")
    else:
        st.metric("Max Diameter", "Unknown")
with d2:
    st.metric("Abs. Magnitude (H)", f"{asteroid['magnitude']:.2f}" if pd.notna(asteroid["magnitude"]) else "—")
with d3:
    moid = asteroid.get("min_orbit_intersection")
    moid_ld = float(moid) * 389.17 if pd.notna(moid) else None
    st.metric(
        "Closest Orbital Pass",
        f"{float(moid):.5f} AU" if pd.notna(moid) else "—",
        delta=f"≈ {moid_ld:.1f} lunar distances" if moid_ld else None,
        delta_color="off",
    )
with d4:
    arc = asteroid.get("data_arc_days")
    st.metric(
        "Observation Arc",
        f"{int(arc):,} days" if pd.notna(arc) else "—",
        delta=f"≈ {int(arc) // 365} years" if pd.notna(arc) else None,
        delta_color="off",
    )

st.markdown("<br>", unsafe_allow_html=True)

tab_orbital, tab_obs, tab_approaches, tab_ai = st.tabs([
    "🪐 Orbital Data", "📡 Observations", "🌍 Close Approaches", "🤖 AI Profile"
])

with tab_orbital:
    o1, o2 = st.columns(2)
    orbital_fields = [
        ("Semi-major axis", "semi_major_axis", "AU", "Average distance from the Sun"),
        ("Eccentricity", "eccentricity", "", "How oval the orbit is (0=circle, 1=parabola)"),
        ("Inclination", "inclination", "°", "Tilt of orbit relative to Earth's orbital plane"),
        ("Orbital period", "orbital_period", "days", "Time for one complete orbit around the Sun"),
        ("Perihelion distance", "perihelion_distance", "AU", "Closest point to the Sun"),
        ("Aphelion distance", "aphelion_distance", "AU", "Farthest point from the Sun"),
        ("Jupiter Tisserand", "jupiter_tisserand", "", "Distinguishes asteroids from comets (>3 = asteroid-like)"),
        ("Ascending node", "ascending_node_longitude", "°", "Where orbit crosses the ecliptic plane going north"),
    ]
    for i, (label, col, unit, note) in enumerate(orbital_fields):
        target = o1 if i % 2 == 0 else o2
        val = asteroid.get(col)
        if pd.notna(val):
            target.metric(f"{label} ({unit})" if unit else label, f"{float(val):.4f}", delta=note, delta_color="off")
        else:
            target.metric(label, "—")

    if pd.notna(asteroid.get("orbit_class_desc")):
        st.info(f"**Orbit class:** {asteroid['orbit_class_desc']}")

with tab_obs:
    o1, o2 = st.columns(2)
    with o1:
        st.metric("First Observation", asteroid.get("first_observation_date", "—"))
        st.metric("Last Observation", asteroid.get("last_observation_date", "—"))
        st.metric("Observations Used", f"{int(asteroid['observations_used']):,}" if pd.notna(asteroid.get("observations_used")) else "—")
    with o2:
        st.metric("Orbit Determination Date", asteroid.get("orbit_determination_date", "—"))
        st.metric("Orbit Uncertainty", asteroid.get("orbit_uncertainty", "—"))
        sentry_str = "Yes — under impact monitoring" if asteroid.get("sentry") else "No"
        st.metric("Sentry Watch", sentry_str)

    if asteroid.get("nasa_url"):
        st.markdown(f"[View on NASA/JPL website]({asteroid['nasa_url']})")

with tab_approaches:
    approaches = parse_close_approaches(asteroid.get("close_approach_data", ""))
    if not approaches:
        st.info("No close approach data available for this asteroid.")
    else:
        st.markdown(
            f"**{len(approaches)} recorded close approaches** (historical + projected) with Earth or other bodies."
        )
        rows = []
        for a in approaches:
            try:
                rows.append({
                    "Date": a.get("close_approach_date", "—"),
                    "Body": a.get("orbiting_body", "—"),
                    "Miss Distance (km)": f"{float(a['miss_distance']['kilometers']):,.0f}",
                    "Miss Distance (lunar)": f"{float(a['miss_distance']['lunar']):.1f} LD",
                    "Speed (km/s)": f"{float(a['relative_velocity']['kilometers_per_second']):.2f}",
                })
            except (KeyError, ValueError, TypeError):
                continue
        if rows:
            approach_df = pd.DataFrame(rows)
            approach_df = approach_df.sort_values("Date")
            st.dataframe(approach_df, use_container_width=True, hide_index=True)

with tab_ai:
    st.markdown("#### AI-Generated Profile")
    st.markdown(
        "Click the button below to have Llama 3.2 write a plain-English profile "
        "of this asteroid — what makes it interesting, how big it really is, and whether "
        "you should be worried about it."
    )

    if not is_available():
        st.warning("Ollama is not reachable. Make sure it's running locally.")
    else:
        if st.button("✨ Generate AI Profile", type="primary"):
            approaches_summary = ""
            approaches = parse_close_approaches(asteroid.get("close_approach_data", ""))
            if approaches:
                earth_apps = [a for a in approaches if a.get("orbiting_body") == "Earth"]
                if earth_apps:
                    closest_app = min(earth_apps, key=lambda a: float(a["miss_distance"]["kilometers"]))
                    approaches_summary = (
                        f"It has {len(earth_apps)} recorded/projected Earth approaches. "
                        f"The closest brings it to {float(closest_app['miss_distance']['kilometers']):,.0f} km "
                        f"({float(closest_app['miss_distance']['lunar']):.1f} lunar distances) "
                        f"on {closest_app['close_approach_date']}."
                    )

            diam_text = ""
            if pd.notna(asteroid.get("diameter_max_m")):
                dm = asteroid["diameter_max_m"]
                diam_text = f"{dm:.0f} metres ({dm / 1000:.2f} km)" if dm >= 1000 else f"{dm:.0f} metres"

            prompt = f"""Write an engaging, plain-English profile of asteroid '{asteroid['name']}' \
for a non-technical audience. Include:
1. A catchy opening sentence about what this asteroid is
2. Its size in relatable terms (compare to a landmark or everyday object)
3. Its orbit type ({ORBIT_LABELS.get(asteroid['orbit_class_type'], asteroid['orbit_class_type'])}) explained simply
4. Whether it's potentially hazardous and what that actually means for the public
5. One or two interesting facts from its orbital data
6. A reassuring closing sentence

Key facts to work with:
- Designation: {asteroid.get('designation', '—')}
- Max diameter: {diam_text or '—'}
- Absolute magnitude: {asteroid.get('magnitude', '—')}
- Eccentricity: {asteroid.get('eccentricity', '—')} (0=circle, 1=very elongated)
- Orbital period: {asteroid.get('orbital_period', '—')} days
- Perihelion (closest to Sun): {asteroid.get('perihelion_distance', '—')} AU
- Aphelion (farthest from Sun): {asteroid.get('aphelion_distance', '—')} AU
- Orbit uncertainty: {asteroid.get('orbit_uncertainty', '—')} (0=best possible)
- Potentially hazardous: {asteroid.get('potentially_hazardous', False)}
- Sentry monitored: {asteroid.get('sentry', False)}
- {approaches_summary}

Write in a warm, enthusiastic tone. Keep it to 3–4 short paragraphs."""

            with st.spinner("Generating profile..."):
                profile = generate(prompt)

            if profile.startswith("[Could not reach"):
                st.error(profile)
            else:
                st.markdown(profile)
