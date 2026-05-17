import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pandas as pd
import streamlit as st

from utils.neo_data import load_neo
from utils.ollama_client import OLLAMA_MODEL, generate, is_available

st.markdown("# 🔍 NEO Explorer")
st.markdown("Filter, search, and dive into individual close approach events.")
st.divider()

df = load_neo()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔍 Filters")

    search = st.text_input("Search by name", placeholder="e.g. 2020 VT4, 433")

    hazard_opt = st.selectbox("Hazard status", ["All", "Hazardous only", "Non-hazardous only"])

    diam_min = float(df["est_diameter_max"].min())
    diam_max = float(df["est_diameter_max"].max())
    size_range = st.slider("Max diameter (km)", diam_min, diam_max, (diam_min, diam_max), format="%.4f km")

    vel_min = float(df["relative_velocity"].min())
    vel_max = float(df["relative_velocity"].max())
    vel_range = st.slider("Relative velocity (km/h)", vel_min, vel_max, (vel_min, vel_max), format="%.0f")

    dist_min = float(df["miss_distance"].min())
    dist_max = float(df["miss_distance"].max())
    dist_range = st.slider("Miss distance (km)", dist_min, dist_max, (dist_min, dist_max), format="%.0f")

    sort_map = {
        "Closest miss first":     ("miss_distance",    True),
        "Furthest miss first":    ("miss_distance",    False),
        "Fastest first":          ("relative_velocity", False),
        "Slowest first":          ("relative_velocity", True),
        "Largest first":          ("est_diameter_max", False),
        "Smallest first":         ("est_diameter_max", True),
        "Highest danger score":   ("danger_score",     False),
        "Name (A→Z)":             ("name",             True),
    }
    sort_choice = st.selectbox("Sort by", list(sort_map.keys()))

    st.markdown("---")
    st.caption(f"Model: `{OLLAMA_MODEL}`")
    if is_available():
        st.success("AI ready")
    else:
        st.warning("AI offline")

# ── Apply filters ─────────────────────────────────────────────────────────────
filtered = df.copy()

if search:
    filtered = filtered[filtered["name"].str.contains(search, case=False, na=False)]
if hazard_opt == "Hazardous only":
    filtered = filtered[filtered["hazardous"]]
elif hazard_opt == "Non-hazardous only":
    filtered = filtered[~filtered["hazardous"]]

filtered = filtered[
    (filtered["est_diameter_max"] >= size_range[0]) & (filtered["est_diameter_max"] <= size_range[1]) &
    (filtered["relative_velocity"] >= vel_range[0]) & (filtered["relative_velocity"] <= vel_range[1]) &
    (filtered["miss_distance"] >= dist_range[0])    & (filtered["miss_distance"] <= dist_range[1])
]

sort_col, sort_asc = sort_map[sort_choice]
filtered = filtered.sort_values(sort_col, ascending=sort_asc, na_position="last")

# ── Results table ─────────────────────────────────────────────────────────────
st.markdown(f"### {len(filtered):,} approaches found")

if filtered.empty:
    st.info("No results match your filters.")
    st.stop()

display = filtered[[
    "name", "hazardous", "est_diameter_max", "relative_velocity",
    "miss_distance", "absolute_magnitude", "danger_score",
]].copy()

display.columns = [
    "Name", "Hazardous?", "Max Diameter (km)", "Speed (km/h)",
    "Miss Distance (km)", "Abs. Magnitude", "Danger Score",
]
display["Hazardous?"]        = display["Hazardous?"].map({True: "⚠️ Yes", False: "✅ No"})
display["Max Diameter (km)"] = display["Max Diameter (km)"].round(4)
display["Speed (km/h)"]      = display["Speed (km/h)"].round(0)
display["Miss Distance (km)"] = display["Miss Distance (km)"].round(0)
display["Danger Score"]      = display["Danger Score"].round(4)

event = st.dataframe(
    display.reset_index(drop=True),
    use_container_width=True,
    height=380,
    on_select="rerun",
    selection_mode="single-row",
)

# ── Detail panel ──────────────────────────────────────────────────────────────
selected_rows = event.selection.rows if hasattr(event, "selection") else []
if not selected_rows:
    st.info("👆 Click any row to see that approach's full profile.")
    st.stop()

row = filtered.iloc[selected_rows[0]]
st.divider()
st.markdown(f"## 🌍 {row['name']}")

haz_color = "#FF3355" if row["hazardous"] else "#22AA66"
haz_label = "⚠️ Potentially Hazardous" if row["hazardous"] else "✅ Not Hazardous"
st.markdown(
    f'<span style="background:{haz_color};color:white;padding:4px 14px;border-radius:20px;'
    f'font-size:0.85rem;font-weight:600">{haz_label}</span>',
    unsafe_allow_html=True,
)
st.markdown("<br>", unsafe_allow_html=True)

d1, d2, d3, d4 = st.columns(4)
with d1:
    diam = row["est_diameter_max"]
    st.metric("Max Diameter", f"{diam:.4f} km", delta=f"≈ {diam*1000:.0f} metres", delta_color="off")
with d2:
    vel = row["relative_velocity"]
    st.metric("Speed", f"{vel:,.0f} km/h", delta=f"≈ {vel/3600:.1f} km/s", delta_color="off")
with d3:
    dist = row["miss_distance"]
    moon_ratio = dist / 384400
    st.metric("Miss Distance", f"{dist:,.0f} km", delta=f"≈ {moon_ratio:.2f}× Moon distance", delta_color="off")
with d4:
    st.metric("Danger Score", f"{row['danger_score']:.4f}", delta="0 = safe · 1 = extreme", delta_color="off")

st.markdown("<br>", unsafe_allow_html=True)

tab_stats, tab_context, tab_ai = st.tabs(["📊 Full Stats", "🌐 Context", "🤖 AI Profile"])

with tab_stats:
    s1, s2 = st.columns(2)
    with s1:
        st.metric("Absolute Magnitude", f"{row['absolute_magnitude']:.2f}" if pd.notna(row.get("absolute_magnitude")) else "—")
        st.metric("Min Diameter (km)", f"{row['est_diameter_min']:.4f}" if pd.notna(row.get("est_diameter_min")) else "—")
        st.metric("Sentry Object", "Yes" if row.get("sentry_object") else "No")
    with s2:
        st.metric("Orbiting Body", row.get("orbiting_body", "Earth"))
        st.metric("ID", str(row.get("id", "—")))

with tab_context:
    dist = row["miss_distance"]
    vel  = row["relative_velocity"]
    diam = row["est_diameter_max"]
    moon = dist / 384400
    geo  = dist / 35786
    bullet_times = vel / 3600 / 0.001  # how many times faster than bullet (~1 km/s)

    st.markdown(f"""
    #### Putting the numbers in plain English

    **Distance:** {row['name']} passed at **{dist:,.0f} km** from Earth.
    - That's **{moon:.2f}×** the distance to the Moon
    - {'Closer than geostationary satellites (35,786 km)!' if dist < 35786 else f'{geo:.1f}× the altitude of geostationary satellites'}
    - {'Closer than the International Space Station orbit (~408 km)!' if dist < 408 else ''}

    **Speed:** It was travelling at **{vel:,.0f} km/h** — roughly **{vel/900:.0f}× the speed of a commercial aircraft**.
    At that speed it would cross the Atlantic Ocean in about **{3500 / (vel/3600):.0f} seconds**.

    **Size:** Estimated at up to **{diam:.4f} km** wide ({diam*1000:.0f} metres).
    {
        "That's roughly the size of a large building — local devastation if it hit." if diam < 0.14
        else "That's larger than 140 m — the threshold for being classed as potentially hazardous." if diam < 1
        else f"At {diam:.1f} km wide, this is a significant object capable of regional to continental-scale effects."
    }

    **But remember:** This was a recorded **miss**. Earth was never in danger.
    """)

with tab_ai:
    st.markdown("#### AI-Generated Profile")
    if not is_available():
        st.warning("Ollama is not reachable. Make sure it's running locally.")
    else:
        if st.button("✨ Generate AI Profile", type="primary"):
            dist = row["miss_distance"]
            vel  = row["relative_velocity"]
            diam = row["est_diameter_max"]

            prompt = f"""Write an engaging, plain-English profile of the NEO close approach event for '{row['name']}' \
for a non-technical audience. Cover:
1. A dramatic but accurate opening about how close this came
2. Its size compared to something relatable (a football pitch, a skyscraper, a city block, etc.)
3. How fast it was travelling — in terms people can grasp
4. Whether it's hazardous and what that means
5. One 'wow factor' — something that makes this particular approach remarkable or interesting
6. A reassuring close — this was a miss, Earth is fine

Numbers to work with:
- Name: {row['name']}
- Estimated diameter: {diam:.4f} km ({diam*1000:.0f} metres)
- Relative velocity: {vel:,.0f} km/h ({vel/3600:.2f} km/s)
- Miss distance: {dist:,.0f} km ({dist/384400:.3f}× Moon distance)
- Hazardous: {row['hazardous']}
- Absolute magnitude: {row.get('absolute_magnitude', 'unknown')}
- Danger score: {row['danger_score']:.4f} (0=no concern, 1=extreme)

Moon distance = 384,400 km. Geostationary satellites = 35,786 km. ISS = ~408 km.
Write 3–4 short paragraphs. Warm, enthusiastic tone."""

            with st.spinner("Generating profile..."):
                profile = generate(prompt)
            if profile.startswith("[Could not reach"):
                st.error(profile)
            else:
                st.markdown(profile)
