import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from utils.data import build_ollama_context
from utils.neo_data import build_neo_ollama_context
from utils.star_data import build_star_ollama_context
from utils.ollama_client import OLLAMA_MODEL, get_available_models, is_available, stream_chat
from utils.styles import label_badge

st.markdown(label_badge("Asteroids · NEO · Stars"), unsafe_allow_html=True)
st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
st.markdown("# Ask the AI")
st.markdown(
    "<p style='color:#6B7A99;font-size:0.95rem;margin-top:0'>"
    "Chat with Llama 3.2 about any of the three datasets — 2,000 near-Earth asteroids, "
    "90,836 close approach events, and 240 classified stars. Ask anything."
    "</p>",
    unsafe_allow_html=True,
)
st.divider()

# ── Ollama status check ────────────────────────────────────────────────────────
if not is_available():
    st.error(
        "**Ollama is not reachable.**\n\n"
        "Make sure Ollama is running on your machine. "
        "If you're running inside Docker, it connects via `host.docker.internal:11434`.\n\n"
        "Start Ollama with: `ollama serve`"
    )
    st.stop()

# ── Build the unified system prompt ───────────────────────────────────────────
@st.cache_data(show_spinner=False)
def build_unified_context() -> str:
    asteroid_ctx = build_ollama_context()
    neo_ctx = build_neo_ollama_context()
    star_ctx = build_star_ollama_context()

    return f"""You are a space science communicator with expert knowledge across three NASA datasets. \
Answer questions clearly, accurately, and with enthusiasm. Use plain English and vivid analogies. \
Never use jargon without immediately explaining it.

You have detailed knowledge of the following datasets:

══════════════════════════════════════════
DATASET 1: NEAR-EARTH ASTEROIDS (JPL SBDB)
══════════════════════════════════════════
{asteroid_ctx}

══════════════════════════════════════════
DATASET 2: NEO CLOSE APPROACH EVENTS
══════════════════════════════════════════
{neo_ctx}

══════════════════════════════════════════
DATASET 3: STELLAR CLASSIFICATION
══════════════════════════════════════════
{star_ctx}

When answering, draw on whichever dataset(s) are relevant. \
If the user asks about a specific topic (asteroids, close approaches, or stars), focus on that. \
If unsure which dataset applies, briefly clarify and then answer. \
Always be enthusiastic, accessible, and never alarmist."""


system_prompt = build_unified_context()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Settings")

    available_models = get_available_models()
    if available_models:
        default_idx = next(
            (i for i, m in enumerate(available_models) if OLLAMA_MODEL in m), 0
        )
        selected_model = st.selectbox("Model", available_models, index=default_idx)
    else:
        selected_model = OLLAMA_MODEL
        st.info(f"Using `{OLLAMA_MODEL}`")

    st.markdown("---")
    st.markdown("### Suggested questions")
    st.markdown("**Asteroids**")
    asteroid_suggestions = [
        "Which asteroid poses the greatest risk to Earth?",
        "What's the difference between Apollo and Amor asteroids?",
        "How big would an asteroid need to be to end civilisation?",
        "Tell me about 1036 Ganymed",
    ]
    st.markdown("**Close approaches**")
    neo_suggestions = [
        "How often do asteroids pass closer than the Moon?",
        "Which object had the fastest-ever close approach to Earth?",
        "What does 'potentially hazardous' actually mean?",
    ]
    st.markdown("**Stars**")
    star_suggestions = [
        "How does the HR diagram reveal a star's lifecycle?",
        "Why do hypergiants burn out so quickly?",
        "What will happen to our Sun when it dies?",
        "How do we know a star's temperature from its colour?",
    ]

    for suggestion in asteroid_suggestions + neo_suggestions + star_suggestions:
        if st.button(suggestion, use_container_width=True, key=f"sug_{suggestion[:25]}"):
            st.session_state.pending_question = suggestion

    st.markdown("---")
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pop("pending_question", None)
        st.rerun()

    st.caption(
        "The AI has been briefed on all three NASA datasets. "
        "It will answer based on real data and explain things accessibly."
    )

# ── Session state ──────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Conversation display ───────────────────────────────────────────────────────
if not st.session_state.messages:
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #0F1629, #1A2340);
        border: 1px solid #2A3560;
        border-radius: 14px;
        padding: 28px 32px;
        text-align: center;
        margin: 20px 0;
    ">
        <div style="font-size: 3rem; margin-bottom: 12px">🚀</div>
        <h3 style="margin: 0 0 10px 0; color: #60A5FA">Ask about asteroids, close approaches, or stars</h3>
        <p style="color: #8899BB; margin: 0; font-size: 0.95rem">
            I've been briefed on all three NASA datasets — 2,000 asteroids, 90,836 approach events,<br>
            and 240 classified stars. Try a suggestion from the sidebar, or ask your own question.
        </p>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar="🤖" if msg["role"] == "assistant" else "🧑"):
            st.markdown(msg["content"])

# ── Handle suggestion clicks ───────────────────────────────────────────────────
if "pending_question" in st.session_state:
    user_input = st.session_state.pop("pending_question")
else:
    user_input = None

typed_input = st.chat_input("Ask about asteroids, close approaches, stars, or space science...")
if typed_input:
    user_input = typed_input

# ── Process and stream response ────────────────────────────────────────────────
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input)

    messages_for_ollama = [{"role": "system", "content": system_prompt}] + [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]

    with st.chat_message("assistant", avatar="🤖"):
        placeholder = st.empty()
        full_response = ""

        for chunk in stream_chat(messages_for_ollama, model=selected_model):
            full_response += chunk
            placeholder.markdown(full_response + "▌")

        placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    st.rerun()
