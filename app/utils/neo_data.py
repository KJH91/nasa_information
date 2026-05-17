from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

NEO_PATH = Path(__file__).parent.parent.parent / "neo_v2.csv"


@st.cache_data(show_spinner="Loading NEO data...")
def load_neo() -> pd.DataFrame:
    df = pd.read_csv(NEO_PATH)

    for col in ("est_diameter_min", "est_diameter_max", "relative_velocity",
                "miss_distance", "absolute_magnitude"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in ("sentry_object", "hazardous"):
        df[col] = df[col].map({"True": True, "False": False, True: True, False: False}).astype(bool)

    # Danger score: normalised weighted combination of size, speed, and proximity.
    # Higher = more concerning. Purely illustrative — not an official metric.
    max_d = df["est_diameter_max"].max()
    max_v = df["relative_velocity"].max()
    max_dist = df["miss_distance"].max()

    df["danger_score"] = (
        (df["est_diameter_max"] / max_d) * 0.40 +
        (df["relative_velocity"] / max_v) * 0.30 +
        (1 - df["miss_distance"] / max_dist) * 0.30
    ).round(4)

    return df


@st.cache_data(show_spinner=False)
def get_neo_stats() -> dict:
    df = load_neo()
    total = len(df)
    haz = int(df["hazardous"].sum())

    return {
        "total": total,
        "hazardous_count": haz,
        "hazardous_pct": round(haz / total * 100, 1),
        "diameter": {
            "min_km": float(df["est_diameter_min"].min()),
            "max_km": float(df["est_diameter_max"].max()),
            "avg_km": float(df["est_diameter_max"].mean()),
            "median_km": float(df["est_diameter_max"].median()),
        },
        "velocity": {
            "min_kmh": float(df["relative_velocity"].min()),
            "max_kmh": float(df["relative_velocity"].max()),
            "avg_kmh": float(df["relative_velocity"].mean()),
        },
        "miss_distance": {
            "min_km": float(df["miss_distance"].min()),
            "max_km": float(df["miss_distance"].max()),
            "avg_km": float(df["miss_distance"].mean()),
        },
        "closest": df.nsmallest(5, "miss_distance")[
            ["name", "miss_distance", "hazardous", "est_diameter_max", "relative_velocity"]
        ].to_dict("records"),
        "fastest": df.nlargest(5, "relative_velocity")[
            ["name", "relative_velocity", "hazardous", "est_diameter_max"]
        ].to_dict("records"),
        "most_dangerous": df.nlargest(5, "danger_score")[
            ["name", "danger_score", "hazardous", "est_diameter_max", "relative_velocity", "miss_distance"]
        ].to_dict("records"),
        "largest": df.nlargest(5, "est_diameter_max")[
            ["name", "est_diameter_max", "hazardous"]
        ].to_dict("records"),
    }


def build_neo_ollama_context() -> str:
    stats = get_neo_stats()
    d = stats["diameter"]
    v = stats["velocity"]
    m = stats["miss_distance"]

    closest_lines = "\n".join(
        f"  - {r['name']}: {r['miss_distance']:,.0f} km away"
        f"{'  ⚠️ HAZARDOUS' if r['hazardous'] else ''}"
        for r in stats["closest"]
    )
    fastest_lines = "\n".join(
        f"  - {r['name']}: {r['relative_velocity']:,.0f} km/h"
        f"{'  ⚠️ HAZARDOUS' if r['hazardous'] else ''}"
        for r in stats["fastest"]
    )
    dangerous_lines = "\n".join(
        f"  - {r['name']}: danger score {r['danger_score']:.3f}"
        f"{'  ⚠️ HAZARDOUS' if r['hazardous'] else ''}"
        for r in stats["most_dangerous"]
    )

    return f"""You are an enthusiastic, expert astronomer and science communicator helping everyday people \
understand NASA's Near-Earth Object (NEO) close approach dataset. Explain things in plain English, \
use everyday analogies, and be accurate but accessible. Never be alarmist — put risks in perspective.

NEO CLOSE APPROACHES DATASET SUMMARY:
- Total recorded close approach events: {stats['total']:,}
- Of these, classified as hazardous: {stats['hazardous_count']:,} ({stats['hazardous_pct']}%)
- All approaches are with Earth as the orbiting body

SIZE (estimated diameter in km):
- Smallest: {d['min_km']:.4f} km ({d['min_km']*1000:.1f} metres — about the size of a large car)
- Largest: {d['max_km']:.2f} km ({d['max_km']*1000:.0f} metres)
- Average: {d['avg_km']:.3f} km ({d['avg_km']*1000:.0f} metres)
- Median: {d['median_km']:.3f} km ({d['median_km']*1000:.0f} metres)

RELATIVE VELOCITY (speed of approach, km/h):
- Slowest: {v['min_kmh']:,.0f} km/h ({v['min_kmh']/3600:.1f} km/s)
- Fastest: {v['max_kmh']:,.0f} km/h ({v['max_kmh']/3600:.1f} km/s)
- Average: {v['avg_kmh']:,.0f} km/h ({v['avg_kmh']/3600:.1f} km/s)
- For reference: a bullet travels ~3,600 km/h; these are 10–65x faster

MISS DISTANCE (how close they came):
- Closest: {m['min_km']:,.0f} km (closer than many satellites!)
- Farthest: {m['max_km']:,.0f} km (~0.5 AU)
- Average: {m['avg_km']:,.0f} km
- The Moon is ~384,400 km away for reference

TOP 5 CLOSEST APPROACHES:
{closest_lines}

TOP 5 FASTEST:
{fastest_lines}

TOP 5 HIGHEST DANGER SCORE (composite of size + speed + proximity):
{dangerous_lines}

KEY CONCEPTS TO EXPLAIN:
- "Hazardous" = officially meets NASA's PHA criteria (>140m wide AND orbital path within 0.05 AU of Earth)
- Danger score = illustrative composite (not official): 40% size + 30% speed + 30% proximity
- Miss distance is the actual closest distance during the approach event — not the orbital intersection distance
- Even the closest approaches did NOT result in impact — these are all recorded misses
- (2020 VT4) passed at just {m['min_km']:,.0f} km — closer than geostationary satellites (35,786 km)!
- Relative velocity shows how fast the NEO was moving relative to Earth at closest approach

Be enthusiastic, reassuring, and clear. These are all historical events — Earth was never in danger \
from any of them, though some came impressively close by astronomical standards."""
