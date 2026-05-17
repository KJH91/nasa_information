from pathlib import Path

import pandas as pd
import streamlit as st

STARS_PATH = Path(__file__).parent.parent.parent / "Stars.csv"

STAR_TYPES = {
    0: "Brown Dwarf",
    1: "Red Dwarf",
    2: "White Dwarf",
    3: "Main Sequence",
    4: "Supergiant",
    5: "Hypergiant",
}

STAR_TYPE_COLORS = {
    0: "#8B5E3C",   # brown
    1: "#EF4444",   # red
    2: "#CBD5E1",   # cool white
    3: "#FBBF24",   # sun yellow
    4: "#F97316",   # orange
    5: "#60A5FA",   # hot blue
}

SPECTRAL_COLORS = {
    "O": "#93C5FD",   # blue
    "B": "#BAE6FD",   # blue-white
    "A": "#E0F2FE",   # white
    "F": "#FEF9C3",   # yellow-white
    "G": "#FDE68A",   # yellow
    "K": "#FDBA74",   # orange
    "M": "#F87171",   # red
}

# Canonical color names for messy Color column
_COLOR_MAP = {
    "red":              "Red",
    "blue white":       "Blue-White",
    "blue-white":       "Blue-White",
    "white":            "White",
    "yellowish white":  "Yellow-White",
    "pale yellow orange":"Yellow-Orange",
    "blue":             "Blue",
    "whitish":          "White",
    "yellow-white":     "Yellow-White",
    "orange":           "Orange",
    "white-yellow":     "Yellow-White",
    "yellowish":        "Yellow",
    "orange-red":       "Orange-Red",
}

SPECTRAL_DESCRIPTIONS = {
    "O": "Hottest stars, >30,000 K, brilliant blue",
    "B": "Blue-white giants, 10,000–30,000 K",
    "A": "White stars, 7,500–10,000 K (e.g. Sirius)",
    "F": "Yellow-white, 6,000–7,500 K",
    "G": "Yellow dwarfs, 5,200–6,000 K (our Sun)",
    "K": "Orange stars, 3,700–5,200 K",
    "M": "Coolest red stars, <3,700 K — most common",
}


@st.cache_data(show_spinner="Loading star data...")
def load_stars() -> pd.DataFrame:
    df = pd.read_csv(STARS_PATH)

    for col in ("Temperature", "L", "R", "A_M"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["Type"] = df["Type"].astype(int)
    df["Type_Label"] = df["Type"].map(STAR_TYPES)
    df["Color_Clean"] = df["Color"].str.strip().str.lower().map(_COLOR_MAP).fillna("Other")

    return df


@st.cache_data(show_spinner=False)
def get_star_stats() -> dict:
    df = load_stars()

    type_counts = df["Type"].value_counts().sort_index().to_dict()
    spectral_counts = df["Spectral_Class"].value_counts().to_dict()

    return {
        "total": len(df),
        "type_counts": type_counts,
        "spectral_counts": spectral_counts,
        "temperature": {
            "min": int(df["Temperature"].min()),
            "max": int(df["Temperature"].max()),
            "avg": int(df["Temperature"].mean()),
            "sun": 5778,
        },
        "luminosity": {
            "min": float(df["L"].min()),
            "max": float(df["L"].max()),
            "avg": float(df["L"].mean()),
        },
        "radius": {
            "min": float(df["R"].min()),
            "max": float(df["R"].max()),
            "avg": float(df["R"].mean()),
        },
        "magnitude": {
            "min": float(df["A_M"].min()),
            "max": float(df["A_M"].max()),
            "avg": float(df["A_M"].mean()),
        },
        "hottest":   df.nlargest(3, "Temperature")[["Type_Label", "Temperature", "Spectral_Class", "L"]].to_dict("records"),
        "most_luminous": df.nlargest(3, "L")[["Type_Label", "L", "Temperature", "R"]].to_dict("records"),
        "largest":   df.nlargest(3, "R")[["Type_Label", "R", "Temperature", "L"]].to_dict("records"),
        "coolest":   df.nsmallest(3, "Temperature")[["Type_Label", "Temperature", "Spectral_Class", "L"]].to_dict("records"),
    }


def build_star_ollama_context() -> str:
    stats = get_star_stats()

    type_lines = "\n".join(
        f"  - {STAR_TYPES[k]} ({k}): {v} stars" for k, v in stats["type_counts"].items()
    )
    spectral_lines = "\n".join(
        f"  - Class {k}: {v} stars  [{SPECTRAL_DESCRIPTIONS.get(k, '')}]"
        for k, v in sorted(stats["spectral_counts"].items())
    )

    return f"""You are an enthusiastic astronomer and science communicator explaining stellar classification \
to a general audience. Use plain English, vivid analogies, and a warm conversational tone. \
Be accurate but never use jargon without immediately explaining it.

DATASET OVERVIEW:
- Total stars: {stats['total']} (40 of each type — a balanced classification dataset)
- This is a stellar classification dataset used in astronomy and machine learning

STAR TYPES IN THE DATASET:
{type_lines}

SPECTRAL CLASSES (OBAFGKM — from hottest to coolest):
{spectral_lines}

KEY MEASUREMENTS:
- Temperature (Kelvin): {stats['temperature']['min']:,} to {stats['temperature']['max']:,} K
  (Our Sun = {stats['temperature']['sun']:,} K for reference)
- Luminosity (relative to Sun): {stats['luminosity']['min']} to {stats['luminosity']['max']:,.0f} L☉
  (A hypergiant can be 800,000× brighter than our Sun)
- Radius (relative to Sun): {stats['radius']['min']} to {stats['radius']['max']:,.0f} R☉
  (The largest stars are nearly 2,000× the Sun's radius — if placed at Sun's position they'd engulf Saturn)
- Absolute Magnitude: {stats['magnitude']['min']} to {stats['magnitude']['max']}
  (Lower = brighter; Sun is +4.83)

STAR TYPE DESCRIPTIONS:
- Brown Dwarf (Type 0): Failed stars — not quite massive enough to sustain hydrogen fusion. Very cool, very dim.
- Red Dwarf (Type 1): The most common stars in the galaxy. Small, cool, burn fuel slowly — live for trillions of years.
- White Dwarf (Type 2): The burnt-out cores of dead stars. Earth-sized but incredibly dense. Very hot but very faint.
- Main Sequence (Type 3): Normal stars currently fusing hydrogen, including our Sun. The "middle age" of a star's life.
- Supergiant (Type 4): Massive stars in the later stages of life. Hundreds of times the Sun's radius, thousands of times brighter.
- Hypergiant (Type 5): The largest and most luminous known stars. Incredibly rare, short-lived, and extreme in every measurement.

THE HERTZSPRUNG-RUSSELL DIAGRAM:
The HR diagram is the most important chart in stellar astronomy. It plots temperature (x-axis, reversed — hot on left) \
against luminosity (y-axis, log scale). Stars cluster in distinct regions:
- Main Sequence: diagonal band from top-left (hot+bright) to bottom-right (cool+dim)
- Giant branch: upper right (cool but very luminous — large surface area)
- White dwarf region: bottom left (hot but very dim — tiny surface area)
- Supergiants/hypergiants: top of the diagram

ANALOGIES FOR NON-TECHNICAL AUDIENCES:
- Temperature: Red stars are like an electric hob on low. Blue stars are like the tip of a welding torch.
- Luminosity: Our Sun outputs 3.8×10²⁶ watts. A hypergiant outputs hundreds of thousands times that.
- Size: If our Sun were a football, the largest hypergiant would be roughly the size of a city.
- Lifespan: Red dwarfs live trillions of years. Hypergiants burn out in just a few million.

Always be enthusiastic about the scale and wonder of stars. Make comparisons relatable. Never be alarmist."""
