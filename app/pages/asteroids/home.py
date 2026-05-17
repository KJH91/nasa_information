import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import plotly.express as px
import streamlit as st

from utils.data import ORBIT_COLORS, ORBIT_LABELS, get_summary_stats
from utils.styles import ai_status_badge, chart_defaults, label_badge, stat_row

stats = get_summary_stats()

# ── Hero ───────────────────────────────────────────────────────────────────────
left, right = st.columns([3, 1], gap="large")
with left:
    st.markdown(
        label_badge("NASA · JPL Small Body Database"),
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.markdown("# Near-Earth Asteroid Catalogue")
    st.markdown(
        f"<p style='color:#6B7A99;font-size:1rem;max-width:540px;margin-top:0'>"
        f"A detailed look at <strong style='color:#C4CFDE'>{stats['total']:,} near-Earth asteroids</strong> — "
        f"their orbits, sizes, and what they actually mean for life on Earth."
        f"</p>",
        unsafe_allow_html=True,
    )
with right:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    ai_status_badge()

st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

# ── Key numbers ────────────────────────────────────────────────────────────────
stat_row([
    ("Total asteroids",        f"{stats['total']:,}",                          "tracked near Earth"),
    ("Potentially hazardous",  f"{stats['hazardous_count']}",                  f"{stats['hazardous_pct']}% of total"),
    ("Largest",                f"{stats['diameter']['max_m']/1000:.0f} km",    "1036 Ganymed"),
    ("Average size",           f"{stats['diameter']['avg_max_m']/1000:.1f} km","max diameter"),
    ("Under impact watch",     f"{stats['sentry_count']}",                     "NASA Sentry monitored"),
])

st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
st.divider()

# ── Orbit overview ─────────────────────────────────────────────────────────────
left, right = st.columns([1, 1], gap="large")

with left:
    st.markdown("### How they orbit the Sun")

    orbit_counts = stats["orbit_counts"]
    fig = px.pie(
        names=[ORBIT_LABELS.get(k, k) for k in orbit_counts],
        values=list(orbit_counts.values()),
        color_discrete_sequence=[ORBIT_COLORS.get(k, "#444") for k in orbit_counts],
        hole=0.62,
    )
    fig.update_traces(
        textinfo="percent",
        textfont=dict(size=12, color="#E8EDF5"),
        hovertemplate="<b>%{label}</b><br>%{value} asteroids (%{percent})<extra></extra>",
    )
    layout = chart_defaults(300)
    layout.update(showlegend=True, legend=dict(
        orientation="v", x=1.02, y=0.5,
        font=dict(size=11, color="#8B9CC0"),
    ))
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("### Orbit types explained")
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    for code, color, blurb in [
        ("APO", ORBIT_COLORS["APO"],
         "**Apollo** asteroids cross Earth's orbital path. The most common type here — "
         "and the most closely watched."),
        ("AMO", ORBIT_COLORS["AMO"],
         "**Amor** asteroids approach Earth but don't cross our orbit. Less immediately "
         "threatening, though some are enormous."),
        ("ATE", ORBIT_COLORS["ATE"],
         "**Aten** asteroids spend most of their time inside Earth's orbit, only briefly "
         "crossing it on their outward pass."),
        ("IEO", ORBIT_COLORS["IEO"],
         "**Interior Earth Objects** orbit entirely within Earth's orbit — just 5 in this dataset. Very rare."),
    ]:
        count = orbit_counts.get(code, 0)
        st.markdown(
            f'<div style="display:flex;align-items:flex-start;gap:12px;margin-bottom:14px">'
            f'<div style="width:3px;min-width:3px;height:52px;background:{color};border-radius:2px;margin-top:2px"></div>'
            f'<div><p style="margin:0;font-size:0.88rem;line-height:1.55;color:#C4CFDE">{blurb}</p>'
            f'<span style="color:#3D4E6B;font-size:0.75rem">{count:,} asteroids</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

st.divider()

# ── Hazard explainer ───────────────────────────────────────────────────────────
left, right = st.columns([5, 2], gap="large")

with left:
    st.markdown("### What 'Potentially Hazardous' actually means")
    st.markdown(
        f"Out of {stats['total']:,} asteroids, **{stats['hazardous_count']} are classified as "
        f"Potentially Hazardous Asteroids (PHAs)** — {stats['hazardous_pct']}% of the total. "
        f"That label sounds alarming. It isn't."
    )
    st.markdown(
        "An asteroid earns this classification by meeting two criteria: its orbital path comes "
        "within **0.05 AU** of Earth (about 7.5 million km), and it's larger than **140 metres**. "
        "That's a geometric fact about its orbit — not a prediction that it will hit us."
    )
    st.markdown(
        f"NASA's Sentry impact monitoring system actively tracks **{stats['sentry_count']} objects** "
        f"for any real impact probability. None pose a credible near-term threat. We know these "
        f"orbits extremely well — most have been observed for decades."
    )

with right:
    fig2 = px.pie(
        names=["Hazardous", "Not hazardous"],
        values=[stats["hazardous_count"], stats["total"] - stats["hazardous_count"]],
        color_discrete_sequence=["#EF4444", "#1A2640"],
        hole=0.7,
    )
    fig2.update_traces(
        textinfo="none",
        hovertemplate="<b>%{label}</b><br>%{value:,} asteroids<extra></extra>",
    )
    fig2.add_annotation(
        text=f"<b>{stats['hazardous_pct']}%</b><br><span style='font-size:11px'>hazardous</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=18, color="#E8EDF5"),
        align="center",
    )
    layout2 = chart_defaults(200)
    layout2.update(showlegend=False, margin=dict(t=0, b=0, l=0, r=0))
    fig2.update_layout(**layout2)
    st.plotly_chart(fig2, use_container_width=True)

st.divider()
st.caption("Data: NASA Near-Earth Object Web Service (NeoWs) & JPL Small Body Database · Observations to April 2026")
