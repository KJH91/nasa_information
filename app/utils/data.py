import ast
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).parent.parent.parent / "asteroids_data.csv"

ORBIT_COLORS = {
    "APO": "#FF6B35",
    "AMO": "#4488FF",
    "ATE": "#44FFAA",
    "IEO": "#AA66FF",
}

ORBIT_LABELS = {
    "APO": "Apollo",
    "AMO": "Amor",
    "ATE": "Aten",
    "IEO": "Interior Earth Object",
}


@st.cache_data(show_spinner="Loading asteroid data...")
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)

    numeric_cols = [
        "diameter_min_m", "diameter_max_m", "magnitude", "eccentricity",
        "semi_major_axis", "inclination", "ascending_node_longitude",
        "orbital_period", "perihelion_distance", "perihelion_argument",
        "aphelion_distance", "min_orbit_intersection", "jupiter_tisserand",
        "data_arc_days", "observations_used", "orbit_uncertainty",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in ("potentially_hazardous", "sentry"):
        if col in df.columns:
            df[col] = df[col].map(
                {"True": True, "False": False, True: True, False: False}
            ).astype(bool)

    return df


@st.cache_data(show_spinner=False)
def get_summary_stats() -> dict:
    df = load_data()

    total = len(df)
    hazardous_count = int(df["potentially_hazardous"].sum())
    sentry_count = int(df["sentry"].sum())

    orbit_counts = df["orbit_class_type"].value_counts().to_dict()

    diam = {
        "min_m": float(df["diameter_min_m"].min()),
        "max_m": float(df["diameter_max_m"].max()),
        "avg_max_m": float(df["diameter_max_m"].mean()),
        "median_max_m": float(df["diameter_max_m"].median()),
    }

    mag = {
        "min": float(df["magnitude"].min()),
        "max": float(df["magnitude"].max()),
        "avg": float(df["magnitude"].mean()),
    }

    largest = (
        df.nlargest(5, "diameter_max_m")[["name", "diameter_max_m", "potentially_hazardous"]]
        .to_dict("records")
    )
    closest = (
        df.nsmallest(5, "min_orbit_intersection")[["name", "min_orbit_intersection", "potentially_hazardous"]]
        .to_dict("records")
    )

    return {
        "total": total,
        "hazardous_count": hazardous_count,
        "hazardous_pct": round(hazardous_count / total * 100, 1),
        "sentry_count": sentry_count,
        "orbit_counts": orbit_counts,
        "diameter": diam,
        "magnitude": mag,
        "first_observation": df["first_observation_date"].min(),
        "last_observation": df["last_observation_date"].max(),
        "avg_arc_days": int(df["data_arc_days"].mean()),
        "largest": largest,
        "closest": closest,
    }


def parse_close_approaches(raw) -> list:
    if pd.isna(raw) or str(raw).strip() in ("", "[]"):
        return []
    try:
        return ast.literal_eval(str(raw))
    except Exception:
        return []


def get_orbit_points(
    a: float,
    e: float,
    i: float,
    omega_node: float,
    omega_peri: float,
    n_points: int = 80,
):
    """
    Compute heliocentric 3D orbit points from Keplerian elements.
    Returns (x, y, z) arrays in AU, or (None, None, None) if orbit is invalid.
    """
    if any(pd.isna(v) for v in (a, e, i, omega_node, omega_peri)):
        return None, None, None
    if e >= 1.0 or e < 0 or a <= 0:
        return None, None, None

    i_rad = np.radians(i)
    n_rad = np.radians(omega_node)
    w_rad = np.radians(omega_peri)

    theta = np.linspace(0, 2 * np.pi, n_points)
    r = a * (1 - e**2) / (1 + e * np.cos(theta))

    # Orbital-plane coords
    xo = r * np.cos(theta)
    yo = r * np.sin(theta)

    # Rotate by argument of perihelion (around Z)
    cos_w, sin_w = np.cos(w_rad), np.sin(w_rad)
    x1 = cos_w * xo - sin_w * yo
    y1 = sin_w * xo + cos_w * yo

    # Rotate by inclination (around X)
    cos_i, sin_i = np.cos(i_rad), np.sin(i_rad)
    y2 = cos_i * y1
    z2 = sin_i * y1

    # Rotate by ascending node longitude (around Z)
    cos_n, sin_n = np.cos(n_rad), np.sin(n_rad)
    x3 = cos_n * x1 - sin_n * y2
    y3 = sin_n * x1 + cos_n * y2
    z3 = z2

    return x3, y3, z3


def build_ollama_context() -> str:
    stats = get_summary_stats()

    largest_lines = "\n".join(
        f"  - {a['name']}: ~{a['diameter_max_m'] / 1000:.1f} km wide"
        f"{'  ⚠️ HAZARDOUS' if a['potentially_hazardous'] else ''}"
        for a in stats["largest"]
    )
    closest_lines = "\n".join(
        f"  - {a['name']}: {float(a['min_orbit_intersection']):.6f} AU minimum approach"
        f"{'  ⚠️ HAZARDOUS' if a['potentially_hazardous'] else ''}"
        for a in stats["closest"]
    )

    return f"""You are an enthusiastic, expert astronomer and science communicator helping everyday people \
understand asteroid data from NASA's Near-Earth Object (NEO) database. Your job is to make space science \
approachable, exciting, and clear — never intimidating. Use plain English, everyday analogies, and \
a conversational tone.

DATASET SUMMARY (your knowledge base):
- Total near-Earth asteroids tracked: {stats['total']:,}
- Potentially Hazardous Asteroids (PHAs): {stats['hazardous_count']} ({stats['hazardous_pct']}% of total)
- Under active NASA impact watch (Sentry system): {stats['sentry_count']}

ORBIT TYPES:
- Apollo (APO): {stats['orbit_counts'].get('APO', 0)} asteroids — cross Earth's orbital path. Most dangerous class.
- Amor (AMO): {stats['orbit_counts'].get('AMO', 0)} asteroids — come close but don't cross Earth's orbit.
- Aten (ATE): {stats['orbit_counts'].get('ATE', 0)} asteroids — Earth-crossing, spend most time closer to Sun than us.
- Interior Earth Objects (IEO): {stats['orbit_counts'].get('IEO', 0)} — orbit entirely inside Earth's orbit. Very rare.

SIZE:
- Smallest in dataset: ~{stats['diameter']['min_m']:.0f} metres (size of a house)
- Largest: ~{stats['diameter']['max_m'] / 1000:.0f} km (1036 Ganymed — bigger than a small country)
- Average size: ~{stats['diameter']['avg_max_m'] / 1000:.1f} km
- Median size: ~{stats['diameter']['median_max_m']:.0f} metres

TOP 5 LARGEST:
{largest_lines}

TOP 5 CLOSEST ORBITAL APPROACHES TO EARTH:
{closest_lines}

OBSERVATION HISTORY:
- Earliest observation: {stats['first_observation']}
- Latest observation: {stats['last_observation']}
- Average observation period: ~{stats['avg_arc_days'] // 365} years per asteroid

KEY CONCEPTS TO EXPLAIN CLEARLY:
- "Potentially Hazardous" = passes within 0.05 AU of Earth AND is >140m wide. It does NOT mean imminent impact.
- 1 AU = 150 million km = distance from Earth to Sun
- 1 Lunar Distance = 384,400 km = distance to the Moon
- Absolute Magnitude (H): lower number = bigger/brighter asteroid
- Eccentricity: 0 = perfect circle orbit; close to 1 = very elongated comet-like orbit
- Semi-major axis: average orbital radius from the Sun, in AU
- Orbital period: time to complete one orbit around the Sun
- Sentry system: NASA's automated impact hazard monitoring — only {stats['sentry_count']} asteroids currently tracked (none pose near-term risk)

Always be reassuring: none of the asteroids in this dataset pose an imminent threat. Space agencies worldwide \
actively monitor these objects precisely so we have plenty of warning. Be accurate, be engaging, be fun."""
