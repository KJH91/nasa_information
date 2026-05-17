import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import streamlit as st

from utils.star_data import (
    SPECTRAL_COLORS, SPECTRAL_DESCRIPTIONS, STAR_TYPE_COLORS, STAR_TYPES,
    load_stars,
)
from utils.ollama_client import generate, is_available, OLLAMA_MODEL
from utils.styles import label_badge

st.markdown(label_badge("Stellar Classification Dataset"), unsafe_allow_html=True)
st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
st.markdown("# Star Explorer")
st.markdown(
    "<p style='color:#6B7A99;font-size:0.95rem;margin-top:0'>"
    "Filter the 240-star dataset by any property. Select a row to get a full profile — "
    "and an AI-generated explanation of what makes that star interesting."
    "</p>",
    unsafe_allow_html=True,
)
st.divider()

df = load_stars()

# ── Sidebar filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Filters")

    selected_types = st.multiselect(
        "Star type",
        options=list(STAR_TYPES.values()),
        default=list(STAR_TYPES.values()),
    )

    selected_spectral = st.multiselect(
        "Spectral class",
        options=["O", "B", "A", "F", "G", "K", "M"],
        default=["O", "B", "A", "F", "G", "K", "M"],
        help="From hottest (O) to coolest (M)",
    )

    temp_min = int(df["Temperature"].min())
    temp_max = int(df["Temperature"].max())
    temp_range = st.slider(
        "Temperature range (K)",
        min_value=temp_min,
        max_value=temp_max,
        value=(temp_min, temp_max),
        format="%d K",
    )

    sort_options = {
        "Temperature (hottest first)":  ("Temperature", False),
        "Temperature (coolest first)":  ("Temperature", True),
        "Luminosity (brightest first)": ("L", False),
        "Luminosity (dimmest first)":   ("L", True),
        "Radius (largest first)":       ("R", False),
        "Abs. Magnitude (brightest)":   ("A_M", True),
    }
    sort_choice = st.selectbox("Sort by", list(sort_options.keys()))

    st.markdown("---")
    st.caption(f"Model: `{OLLAMA_MODEL}`")
    if is_available():
        st.success("AI ready")
    else:
        st.warning("AI offline — start Ollama locally")

# ── Apply filters ──────────────────────────────────────────────────────────────
filtered = df[
    df["Type_Label"].isin(selected_types) &
    df["Spectral_Class"].isin(selected_spectral) &
    df["Temperature"].between(temp_range[0], temp_range[1])
].copy()

sort_col, sort_asc = sort_options[sort_choice]
filtered = filtered.sort_values(sort_col, ascending=sort_asc, na_position="last")

# ── Results table ──────────────────────────────────────────────────────────────
st.markdown(f"### {len(filtered)} stars found")

if filtered.empty:
    st.info("No stars match your filters. Try widening the selection.")
    st.stop()

display_df = filtered[["Type_Label", "Spectral_Class", "Temperature", "L", "R", "A_M", "Color_Clean"]].copy()
display_df.columns = ["Type", "Spectral Class", "Temperature (K)", "Luminosity (L☉)", "Radius (R☉)", "Abs. Magnitude", "Color"]
display_df["Temperature (K)"] = display_df["Temperature (K)"].map(lambda v: f"{v:,}")
display_df["Luminosity (L☉)"] = display_df["Luminosity (L☉)"].map(lambda v: f"{v:.4g}")
display_df["Radius (R☉)"] = display_df["Radius (R☉)"].map(lambda v: f"{v:.2f}")
display_df["Abs. Magnitude"] = display_df["Abs. Magnitude"].map(lambda v: f"{v:.2f}")

event = st.dataframe(
    display_df.reset_index(drop=True),
    use_container_width=True,
    height=380,
    on_select="rerun",
    selection_mode="single-row",
)

# ── Star detail panel ──────────────────────────────────────────────────────────
selected_rows = event.selection.rows if hasattr(event, "selection") else []

if not selected_rows:
    st.info("Click any row above to see that star's full profile.")
    st.stop()

star = filtered.iloc[selected_rows[0]]
type_label = star["Type_Label"]
type_color = STAR_TYPE_COLORS.get(int(star["Type"]), "#888")
spec_class = star["Spectral_Class"]
spec_color = SPECTRAL_COLORS.get(spec_class, "#888")

st.divider()
st.markdown(f"## {type_label}")

st.markdown(
    f'<span style="background:{type_color};color:#0C1120;padding:4px 14px;border-radius:20px;'
    f'font-size:0.85rem;font-weight:700">Type {int(star["Type"])} — {type_label}</span> '
    f'<span style="background:{spec_color};color:#0C1120;padding:4px 14px;border-radius:20px;'
    f'font-size:0.85rem;font-weight:700;margin-left:8px">Class {spec_class}</span>',
    unsafe_allow_html=True,
)
st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Temperature", f"{int(star['Temperature']):,} K",
              delta=f"Sun: 5,778 K", delta_color="off")
with c2:
    lum = float(star["L"])
    if lum >= 1000:
        lum_str = f"{lum:,.0f}× Sun"
    elif lum >= 1:
        lum_str = f"{lum:.2f}× Sun"
    else:
        lum_str = f"{lum:.4f}× Sun"
    st.metric("Luminosity", lum_str)
with c3:
    r = float(star["R"])
    st.metric("Radius", f"{r:.2f}× Sun")
with c4:
    st.metric("Abs. Magnitude", f"{float(star['A_M']):.2f}",
              delta="Lower = brighter", delta_color="off")

st.markdown("<br>", unsafe_allow_html=True)

tab_props, tab_context, tab_ai = st.tabs(["Properties", "Context", "AI Profile"])

with tab_props:
    p1, p2 = st.columns(2)
    with p1:
        st.markdown("**Physical measurements**")
        st.markdown(f"- **Temperature:** {int(star['Temperature']):,} K")
        st.markdown(f"- **Luminosity:** {float(star['L']):.6g} L☉")
        st.markdown(f"- **Radius:** {float(star['R']):.4g} R☉")
        st.markdown(f"- **Absolute Magnitude:** {float(star['A_M']):.2f}")
        st.markdown(f"- **Colour:** {star['Color_Clean']}")
    with p2:
        st.markdown("**Classification**")
        st.markdown(f"- **Star type:** {type_label} (Type {int(star['Type'])})")
        st.markdown(f"- **Spectral class:** {spec_class}")
        st.markdown(f"- **Spectral description:** {SPECTRAL_DESCRIPTIONS.get(spec_class, '—')}")

        log_l = np.log10(max(float(star["L"]), 1e-9))
        sun_comparison = ""
        if float(star["L"]) > 100000:
            sun_comparison = "Over 100,000× more luminous than the Sun"
        elif float(star["L"]) > 1000:
            sun_comparison = f"About {float(star['L']):,.0f}× more luminous than the Sun"
        elif float(star["L"]) > 1:
            sun_comparison = f"About {float(star['L']):.1f}× more luminous than the Sun"
        elif float(star["L"]) > 0.01:
            sun_comparison = f"About {(1/float(star['L'])):.0f}× dimmer than the Sun"
        else:
            sun_comparison = "Far dimmer than the Sun"
        if sun_comparison:
            st.markdown(f"- **Luminosity context:** {sun_comparison}")

with tab_context:
    st.markdown("**Where does this star sit in stellar evolution?**")
    context_map = {
        "Brown Dwarf": (
            "Brown dwarfs are failed stars — they formed like stars but never reached the mass "
            "threshold (~80 Jupiter masses) needed to ignite sustained hydrogen fusion. They glow faintly "
            "from gravitational contraction and residual heat. Extremely cool and dim, they blur the line "
            "between a large planet and a small star."
        ),
        "Red Dwarf": (
            "Red dwarfs are the workhorses of the galaxy — making up roughly 70% of all stars. "
            "Small, cool, and fuel-efficient, they can burn for trillions of years. Many host exoplanets "
            "in their habitable zones, though their flares can be intense. Proxima Centauri, our nearest "
            "stellar neighbour, is a red dwarf."
        ),
        "White Dwarf": (
            "White dwarfs are the final stage for most stars (including our Sun). After a star exhausts "
            "its fuel and sheds its outer layers as a planetary nebula, the dense core remains — roughly "
            "Earth-sized but with the mass of a star. They slowly cool over billions of years, no longer "
            "fusing anything."
        ),
        "Main Sequence": (
            "Main sequence stars are in the prime of their lives, steadily fusing hydrogen into helium "
            "in their cores. This is the longest phase of a star's life — our Sun has been here for "
            "4.6 billion years and has roughly another 5 billion to go. On the HR diagram, they form the "
            "prominent diagonal band from top-left (hot, massive) to bottom-right (cool, dim)."
        ),
        "Supergiant": (
            "Supergiants are massive stars in their later life stages, having evolved off the main sequence. "
            "They've exhausted their core hydrogen and expanded dramatically — hundreds of times the Sun's "
            "radius. They fuse progressively heavier elements, racing toward a supernova. Their lifespans "
            "are measured in millions of years, not billions."
        ),
        "Hypergiant": (
            "Hypergiants are the most extreme stars known — the upper limit of stellar mass and luminosity. "
            "They're so massive that radiation pressure from their own light threatens to blow them apart. "
            "Incredibly rare and short-lived (a few million years at most), they end in spectacular "
            "core-collapse supernovae. If one replaced our Sun, its surface would extend past Saturn."
        ),
    }
    st.markdown(context_map.get(type_label, ""))

with tab_ai:
    st.markdown("#### AI-Generated Profile")
    st.markdown(
        "Click below to have Llama 3.2 write a plain-English profile of this star — "
        "what it is, how it compares to our Sun, where it sits in its lifecycle, "
        "and why it's interesting."
    )

    if not is_available():
        st.warning("Ollama is not reachable. Make sure it's running locally.")
    else:
        if st.button("Generate AI Profile", type="primary"):
            prompt = f"""Write an engaging plain-English profile of a star from an astronomy dataset.
This star has the following measured properties:

- Star type: {type_label} (Type {int(star['Type'])})
- Spectral class: {spec_class} ({SPECTRAL_DESCRIPTIONS.get(spec_class, '')})
- Surface temperature: {int(star['Temperature']):,} K (Sun = 5,778 K)
- Luminosity: {float(star['L']):.6g} L☉ (times the Sun's output)
- Radius: {float(star['R']):.4g} R☉ (times the Sun's radius)
- Absolute magnitude: {float(star['A_M']):.2f} (Sun = +4.83; lower = brighter)
- Colour: {star['Color_Clean']}

Write 3–4 short paragraphs covering:
1. What type of star this is and where it sits in the stellar lifecycle
2. Its size, temperature, and brightness compared to our Sun using vivid analogies
3. What makes a star of this type scientifically interesting
4. A closing sentence about what the future holds for it

Use plain English, no unexplained jargon, warm and enthusiastic tone."""

            with st.spinner("Generating profile..."):
                profile = generate(prompt)

            if profile.startswith("[Could not reach"):
                st.error(profile)
            else:
                st.markdown(profile)
