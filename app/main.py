import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
from utils.styles import inject_styles

st.set_page_config(
    page_title="NASA Space Explorer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = {
    "☄️ Asteroids": [
        st.Page("pages/asteroids/home.py",      title="Home",      icon="🏠", url_path="asteroids-home"),
        st.Page("pages/asteroids/dashboard.py", title="Dashboard", icon="📊", url_path="asteroids-dashboard"),
        st.Page("pages/asteroids/explorer.py",  title="Explorer",  icon="🔭", url_path="asteroids-explorer"),
        st.Page("pages/asteroids/orbits.py",    title="3D Orbits", icon="🌌", url_path="asteroids-orbits"),
    ],
    "🌍 NEO Close Approaches": [
        st.Page("pages/neo/overview.py",  title="Overview",       icon="📋", url_path="neo-overview"),
        st.Page("pages/neo/explorer.py",  title="Explorer",       icon="🔍", url_path="neo-explorer"),
        st.Page("pages/neo/analysis.py",  title="Speed & Danger", icon="⚡", url_path="neo-analysis"),
    ],
    "⭐ Stars": [
        st.Page("pages/stars/home.py",      title="Home",        icon="🏠", url_path="stars-home"),
        st.Page("pages/stars/hr_diagram.py", title="HR Diagram", icon="📈", url_path="stars-hr"),
        st.Page("pages/stars/explorer.py",  title="Explorer",    icon="🔭", url_path="stars-explorer"),
    ],
    "🤖 Ask the AI": [
        st.Page("pages/ai_chat.py", title="AI Chat", icon="💬", url_path="ai-chat"),
    ],
}

inject_styles()

pg = st.navigation(pages)
pg.run()
