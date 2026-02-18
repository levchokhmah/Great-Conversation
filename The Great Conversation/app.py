
import streamlit as st
import os
from personas import PERSONAS
from ai_backends import CloudAI, LocalAI, get_available_models
from debate_memory import save_debate, build_history_context

# Get the directory where this script lives (for resolving image paths)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
NEWS_FILE = os.path.join(SCRIPT_DIR, "intelligence_dossiers", "today_news.txt")

# --- Configuration ---
st.set_page_config(
    page_title="Historical Debate Simulator",
    page_icon="🎭",
    layout="wide"
)

# --- Custom CSS ---
st.markdown("""
<style>
    /* ===== Google Fonts ===== */
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;700&family=Inter:wght@300;400;500;600&display=swap');

    /* ===== Dark Background ===== */
    .stApp {
        background: linear-gradient(160deg, #0a0a1a 0%, #1a1035 40%, #0d1b2a 100%);
        color: #e0dbd2;
    }
    .stApp::before {
        content: '';
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: radial-gradient(ellipse at 20% 50%, rgba(120, 80, 200, 0.08) 0%, transparent 60%),
                    radial-gradient(ellipse at 80% 20%, rgba(200, 160, 60, 0.06) 0%, transparent 50%);
        pointer-events: none;
        z-index: 0;
    }

    /* ===== Typography ===== */
    h1, h2, h3, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        font-family: 'Cinzel', Georgia, serif !important;
        color: #d4a847 !important;
        letter-spacing: 0.03em;
    }
    p, li, span, label, .stMarkdown, .stTextInput label, .stSelectbox label, .stNumberInput label {
        font-family: 'Inter', -apple-system, sans-serif !important;
    }
    .stMarkdown {
        color: #c9c3b8;
    }

    /* ===== Sidebar ===== */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #12102a 0%, #1a1535 50%, #0f0d20 100%) !important;
        border-right: 1px solid rgba(212, 168, 71, 0.15) !important;
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #d4a847 !important;
        font-size: 1.1em !important;
    }
    [data-testid="stSidebar"] .stMarkdown {
        color: #a9a3b8 !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(212, 168, 71, 0.2) !important;
    }

    /* ===== Glassmorphism Cards ===== */
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(212, 168, 71, 0.15);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(212, 168, 71, 0.35);
        box-shadow: 0 8px 32px rgba(212, 168, 71, 0.1);
        transform: translateY(-2px);
    }

    /* ===== Hero Header ===== */
    .hero-title {
        font-family: 'Cinzel', Georgia, serif;
        font-size: 2.4em;
        font-weight: 700;
        background: linear-gradient(135deg, #d4a847 0%, #f0d68a 40%, #d4a847 70%, #c49b38 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 0.2em;
        animation: fadeInDown 0.8s ease-out;
    }
    .hero-subtitle {
        font-family: 'Cinzel', Georgia, serif;
        font-size: 1.05em;
        color: #8a7f6e;
        text-align: center;
        font-style: italic;
        margin-bottom: 1.5em;
        animation: fadeInUp 1s ease-out;
    }
    @keyframes fadeInDown {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* ===== VS Badge ===== */
    .vs-badge {
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 1rem auto;
    }
    .vs-badge span {
        font-family: 'Cinzel', Georgia, serif;
        font-size: 1.8em;
        font-weight: 700;
        background: linear-gradient(135deg, #e74c3c, #c0392b);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: none;
        letter-spacing: 0.1em;
    }

    /* ===== Provider Badges ===== */
    .provider-badge {
        display: inline-block;
        padding: 6px 16px;
        border-radius: 24px;
        font-size: 0.85em;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        margin-bottom: 12px;
        letter-spacing: 0.02em;
        animation: fadeInUp 0.6s ease-out;
    }
    .provider-cloud {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    .provider-local {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(17, 153, 142, 0.3);
    }

    /* ===== Chat Messages ===== */
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(8px) !important;
        border: 1px solid rgba(212, 168, 71, 0.12) !important;
        border-radius: 14px !important;
        padding: 1rem !important;
        margin-bottom: 0.8rem !important;
        transition: all 0.3s ease;
        animation: fadeInUp 0.5s ease-out;
    }
    [data-testid="stChatMessage"]:hover {
        border-color: rgba(212, 168, 71, 0.25) !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2) !important;
    }

    /* ===== Buttons ===== */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #d4a847 0%, #b8860b 100%) !important;
        color: #0a0a1a !important;
        border: none !important;
        border-radius: 12px !important;
        font-family: 'Cinzel', Georgia, serif !important;
        font-weight: 600 !important;
        font-size: 1.05em !important;
        padding: 0.6rem 2rem !important;
        letter-spacing: 0.05em !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(212, 168, 71, 0.3) !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(212, 168, 71, 0.45) !important;
        background: linear-gradient(135deg, #e6b84d 0%, #d4a847 100%) !important;
    }
    .stButton > button {
        background: rgba(255, 255, 255, 0.06) !important;
        color: #d4a847 !important;
        border: 1px solid rgba(212, 168, 71, 0.25) !important;
        border-radius: 10px !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        background: rgba(212, 168, 71, 0.1) !important;
        border-color: rgba(212, 168, 71, 0.5) !important;
    }

    /* ===== Inputs ===== */
    .stTextInput input, .stSelectbox select, .stNumberInput input {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(212, 168, 71, 0.2) !important;
        border-radius: 10px !important;
        color: #e0dbd2 !important;
        font-family: 'Inter', sans-serif !important;
    }
    .stTextInput input:focus, .stSelectbox select:focus, .stNumberInput input:focus {
        border-color: #d4a847 !important;
        box-shadow: 0 0 0 2px rgba(212, 168, 71, 0.15) !important;
    }
    [data-testid="stWidgetLabel"] label {
        color: #c9c3b8 !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* ===== Selectbox dropdown ===== */
    [data-testid="stSelectbox"] > div > div {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(212, 168, 71, 0.2) !important;
        border-radius: 10px !important;
        color: #e0dbd2 !important;
    }

    /* ===== Radio Buttons ===== */
    .stRadio > div[role="radiogroup"] > label {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(212, 168, 71, 0.15);
        border-radius: 10px;
        padding: 0.5rem 1rem;
        margin: 0 0.3rem;
        transition: all 0.3s ease;
    }
    .stRadio > div[role="radiogroup"] > label:hover {
        border-color: rgba(212, 168, 71, 0.4);
        background: rgba(212, 168, 71, 0.08);
    }
    .stRadio > div[role="radiogroup"] > label[data-checked="true"] {
        border-color: #d4a847;
        background: rgba(212, 168, 71, 0.12);
    }

    /* ===== Alerts ===== */
    [data-testid="stAlert"] {
        background: rgba(255, 255, 255, 0.04) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(212, 168, 71, 0.15) !important;
    }

    /* ===== Dividers ===== */
    hr {
        border-color: rgba(212, 168, 71, 0.12) !important;
    }

    /* ===== Verdict Card ===== */
    .verdict-card {
        background: rgba(212, 168, 71, 0.06);
        backdrop-filter: blur(12px);
        border: 2px solid rgba(212, 168, 71, 0.3);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.5rem 0;
        text-align: center;
        animation: fadeInUp 0.6s ease-out;
    }
    .verdict-card h2 {
        font-family: 'Cinzel', Georgia, serif;
        color: #d4a847 !important;
        margin-bottom: 0.5rem;
    }

    /* ===== Round Label Pills ===== */
    .round-pill {
        display: inline-block;
        font-family: 'Cinzel', Georgia, serif;
        font-size: 0.95em;
        font-weight: 600;
        color: #d4a847;
        background: rgba(212, 168, 71, 0.08);
        border: 1px solid rgba(212, 168, 71, 0.2);
        border-radius: 24px;
        padding: 6px 20px;
        margin-bottom: 8px;
        letter-spacing: 0.04em;
    }

    /* ===== Tables ===== */
    .stMarkdown table {
        background: rgba(255, 255, 255, 0.03) !important;
        border-radius: 12px !important;
        overflow: hidden;
    }
    .stMarkdown th {
        background: rgba(212, 168, 71, 0.1) !important;
        color: #d4a847 !important;
        font-family: 'Cinzel', Georgia, serif !important;
    }
    .stMarkdown td {
        color: #c9c3b8 !important;
        border-color: rgba(212, 168, 71, 0.1) !important;
    }

    /* ===== Expander ===== */
    [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(212, 168, 71, 0.12) !important;
        border-radius: 12px !important;
    }

    /* ===== Caption ===== */
    .stCaption, [data-testid="stCaption"] {
        color: #6b6560 !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* ===== Pulse animation for live streaming ===== */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }
    .streaming-cursor {
        animation: pulse 1s infinite;
    }

    /* ===== Image styling ===== */
    [data-testid="stImage"] img {
        border-radius: 14px;
        border: 2px solid rgba(212, 168, 71, 0.2);
        transition: all 0.3s ease;
    }
    [data-testid="stImage"] img:hover {
        border-color: rgba(212, 168, 71, 0.5);
        box-shadow: 0 8px 30px rgba(212, 168, 71, 0.15);
        transform: scale(1.02);
    }

    /* ===== Success/Warning/Error boxes in dark ===== */
    [data-testid="stAlert"][data-baseweb] {
        backdrop-filter: blur(8px) !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if "api_key" not in st.session_state:
    st.session_state.api_key = os.getenv("GEMINI_API_KEY", "")
    if not st.session_state.api_key:
        try:
            st.session_state.api_key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass

if "ai_provider" not in st.session_state:
    st.session_state.ai_provider = "☁️ Cloud AI (Gemini)"

if "local_model" not in st.session_state:
    st.session_state.local_model = "gemma3:1b"

if "debate_complete" not in st.session_state:
    st.session_state.debate_complete = False
if "transcript_rounds" not in st.session_state:
    st.session_state.transcript_rounds = []
if "debate_config" not in st.session_state:
    st.session_state.debate_config = {}

# --- Sidebar ---
with st.sidebar:
    st.title("⚙️ Settings")

    # --- AI Provider Selection ---
    st.markdown("### 🤖 AI Provider")
    provider = st.radio(
        "Choose your AI engine:",
        ["☁️ Cloud AI (Gemini)", "🖥️ Local AI (Ollama)"],
        index=0 if st.session_state.ai_provider == "☁️ Cloud AI (Gemini)" else 1,
        help="Cloud AI uses Google Gemini (requires API key). Local AI uses Ollama running on your machine."
    )
    st.session_state.ai_provider = provider

    st.markdown("---")

    # --- Cloud AI Settings ---
    if provider == "☁️ Cloud AI (Gemini)":
        st.markdown("### ☁️ Cloud Settings")
        entered_key = st.text_input(
            "Gemini API Key",
            value=st.session_state.api_key,
            type="password",
            help="Paste a new key here if your current one hits the rate limit."
        )
        if entered_key != st.session_state.api_key:
            st.session_state.api_key = entered_key
            st.rerun()

        if st.session_state.api_key:
            st.success("✅ API Key set")
        else:
            st.warning("⚠️ No API Key")

        if st.button("🗑️ Clear Key"):
            st.session_state.api_key = ""
            st.rerun()

    # --- Local AI Settings ---
    else:
        st.markdown("### 🖥️ Local Settings")

        # Fetch available models from Ollama
        available_models = get_available_models()

        if available_models:
            selected_model = st.selectbox(
                "Select Ollama Model",
                available_models,
                index=available_models.index(st.session_state.local_model)
                if st.session_state.local_model in available_models
                else 0,
                help="Choose which locally installed model to use."
            )
            st.session_state.local_model = selected_model

            # Check connection
            test_ai = LocalAI(model_name=selected_model)
            connected, status_msg = test_ai.check_connection()
            if connected:
                st.success(status_msg)
            else:
                st.warning(status_msg)
        else:
            st.error(
                "❌ Cannot connect to Ollama.\n\n"
                "Make sure Ollama is running:\n"
                "```\nollama serve\n```"
            )

        st.markdown("---")
        st.markdown("**💡 Tip:** Local AI uses enhanced prompts to keep characters in role with smaller models.")

    # --- Intelligence Dossier Status ---
    st.markdown("---")
    st.markdown("### 📰 Today's News")
    if os.path.exists(NEWS_FILE):
        with open(NEWS_FILE, "r", encoding="utf-8") as f:
            news_content = f.read().strip()
        if news_content:
            line_count = len(news_content.splitlines())
            st.success(f"📄 Loaded ({line_count} lines)")
            with st.expander("Preview news"):
                st.text(news_content[:500] + ("..." if len(news_content) > 500 else ""))
        else:
            st.caption("File is empty — paste news into `today_news.txt`")
    else:
        st.caption("No `intelligence_dossiers/today_news.txt` found.")
    st.caption("💡 Paste raw news into `intelligence_dossiers/today_news.txt` to give ALL characters current-world knowledge.")

    st.markdown("---")
    st.markdown("**About**")
    st.markdown(
        "This app simulates a debate between historical figures using AI. "
        "Choose between **Cloud AI** (Google Gemini) for maximum quality "
        "or **Local AI** (Ollama) for privacy and offline use."
    )


# --- Build the AI Backend ---
def get_ai_backend():
    """Create the appropriate AI backend based on user selection."""
    if st.session_state.ai_provider == "☁️ Cloud AI (Gemini)":
        if not st.session_state.api_key:
            return None
        return CloudAI(api_key=st.session_state.api_key)
    else:
        return LocalAI(model_name=st.session_state.local_model)


def get_persona_prompt(persona_data: dict) -> str:
    """Get the appropriate prompt based on the AI provider.
    Cloud AI uses the standard prompt; Local AI uses the enhanced local_prompt.
    """
    if st.session_state.ai_provider == "🖥️ Local AI (Ollama)":
        return persona_data.get("local_prompt", persona_data["prompt"])
    return persona_data["prompt"]


def load_today_news() -> str:
    """Load the shared today_news.txt file for all characters.
    Returns the news text, or empty string if not found.
    """
    if os.path.exists(NEWS_FILE):
        try:
            with open(NEWS_FILE, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            return ""
    return ""


# --- Main App Logic ---
def main():
    # Hero Header
    st.markdown(
        '<div class="hero-title">🎭 The Great Conversation</div>'
        '<div class="hero-subtitle">"History is a set of lies agreed upon." — Napoleon Bonaparte</div>',
        unsafe_allow_html=True
    )

    # Show current provider badge
    if st.session_state.ai_provider == "☁️ Cloud AI (Gemini)":
        st.markdown(
            '<span class="provider-badge provider-cloud">☁️ Cloud AI — Gemini</span>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f'<span class="provider-badge provider-local">🖥️ Local AI — {st.session_state.local_model}</span>',
            unsafe_allow_html=True
        )

    # Check readiness
    ai = get_ai_backend()
    if ai is None:
        if st.session_state.ai_provider == "☁️ Cloud AI (Gemini)":
            st.warning("Please enter your Gemini API Key in the sidebar to continue.")
        else:
            st.warning("Please make sure Ollama is running and a model is selected.")
        return

    # Determine word limit based on provider
    is_local = st.session_state.ai_provider == "🖥️ Local AI (Ollama)"
    word_limit = "under 100 words" if is_local else "under 150 words"

    # Layout: Two columns for character selection with VS badge
    col1, col_vs, col2 = st.columns([5, 1, 5])

    with col1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("⚔️ Thesis (Proponent)")
        char1_name = st.selectbox("Select Figure 1", list(PERSONAS.keys()), index=0)
        char1_data = PERSONAS[char1_name]
        img1_path = os.path.join(SCRIPT_DIR, char1_data["image"])
        if os.path.exists(img1_path):
            st.image(img1_path, width=200)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_vs:
        st.markdown('<div class="vs-badge"><span>VS</span></div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("🛡️ Antithesis (Opponent)")
        remaining_chars = [c for c in PERSONAS.keys() if c != char1_name]
        char2_name = st.selectbox("Select Figure 2", remaining_chars, index=0)
        char2_data = PERSONAS[char2_name]
        img2_path = os.path.join(SCRIPT_DIR, char2_data["image"])
        if os.path.exists(img2_path):
            st.image(img2_path, width=200)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")
    col_topic, col_rounds = st.columns([3, 1])
    with col_topic:
        topic = st.text_input("📜 Debate Topic", "The impact of Artificial Intelligence on humanity")
    with col_rounds:
        total_rounds = st.number_input("Rounds", min_value=2, max_value=20, value=6, step=1)

    start_debate = st.button("🔥 Start Debate", type="primary")

    # Container for the debate chat
    chat_container = st.container()

    if start_debate and topic:
        # Clear any previous debate state
        st.session_state.debate_complete = False
        st.session_state.transcript_rounds = []
        st.session_state.debate_config = {}

        with chat_container:
            speakers = [
                (char1_name, char1_data),
                (char2_name, char2_data),
            ]

            last_response = ""
            transcript_rounds = []  # collect for saving & judging

            # --- Selective Librarian: load relevant past debates ---
            history_block = build_history_context(char1_name, char2_name, topic)
            if history_block:
                st.info("📚 Historical context loaded — relevant past debates injected.")

            for round_num in range(1, total_rounds + 1):
                current_name, current_data = speakers[(round_num - 1) % 2]
                opponent_name, _ = speakers[round_num % 2]

                # Get the right prompt for the current AI provider
                persona_prompt = get_persona_prompt(current_data)

                # Determine avatar
                img_path = os.path.join(SCRIPT_DIR, current_data["image"])
                avatar = img_path if os.path.exists(img_path) else None

                # Round label
                if round_num == 1:
                    label = f"Round {round_num}: {current_name}'s Opening (Thesis)"
                elif round_num == 2:
                    label = f"Round {round_num}: {current_name} Responds (Antithesis)"
                elif round_num == total_rounds:
                    label = f"Round {round_num}: {current_name}'s Closing Statement"
                else:
                    label = f"Round {round_num}: {current_name} Responds"

                st.markdown(f'<div class="round-pill">{label}</div>', unsafe_allow_html=True)

                with st.chat_message(current_name, avatar=avatar):
                    # Load shared news context
                    today_news = load_today_news()
                    news_block = ""
                    if today_news:
                        news_block = (
                            f"\n\nINTELLIGENCE BRIEFING (current world news — use this to "
                            f"strengthen your arguments, reference modern events through "
                            f"your historical perspective):\n{today_news}\n"
                        )

                    # Build the prompt
                    if round_num == 1:
                        prompt = (
                            f"{persona_prompt}\n\n"
                            f"TOPIC: {topic}\n"
                            f"OPPONENT: {opponent_name}\n"
                            f"{news_block}"
                            f"{history_block}"
                            f"You are starting the debate. Make a clear statement of your position "
                            f"(The Thesis) on this topic. Address your opponent directly if you wish. "
                            f"Keep it concise ({word_limit})."
                        )
                    elif round_num == total_rounds:
                        prompt = (
                            f"{persona_prompt}\n\n"
                            f"TOPIC: {topic}\n"
                            f"OPPONENT: {opponent_name}\n"
                            f"The opponent ({opponent_name}) has just argued: '{last_response}'\n"
                            f"{news_block}"
                            f"{history_block}"
                            f"This is the FINAL round. Deliver a powerful closing statement that "
                            f"summarizes your position and delivers your strongest argument. "
                            f"Keep it concise ({word_limit})."
                        )
                    else:
                        prompt = (
                            f"{persona_prompt}\n\n"
                            f"TOPIC: {topic}\n"
                            f"OPPONENT: {opponent_name}\n"
                            f"The opponent ({opponent_name}) has just argued: '{last_response}'\n"
                            f"{news_block}"
                            f"{history_block}"
                            f"Respond with a sharp counter-argument. Challenge their logic and "
                            f"strengthen your own position. Keep it concise ({word_limit})."
                        )

                    placeholder = st.empty()
                    full_response = ""

                    try:
                        for chunk in ai.generate(prompt, stream=True):
                            full_response += chunk
                            placeholder.markdown(full_response + "▌")
                        placeholder.markdown(full_response)
                    except Exception as e:
                        st.error(f"Error in Round {round_num}: {e}")
                        return

                    last_response = full_response
                    transcript_rounds.append({
                        "speaker": current_name,
                        "label": label,
                        "text": full_response,
                    })

            st.success(f"🏛️ The Great Conversation has concluded! {total_rounds} rounds of dialectical fire. 🔥")

            # Persist debate data to session state so it survives re-runs
            st.session_state.transcript_rounds = transcript_rounds
            st.session_state.debate_config = {
                "char1_name": char1_name,
                "char2_name": char2_name,
                "topic": topic,
                "total_rounds": total_rounds,
            }
            st.session_state.debate_complete = True

    # ============================================================
    # BICAMERAL JUDGING SYSTEM  (lives outside the start_debate block
    # so it survives Streamlit re-runs when the user clicks buttons)
    # ============================================================
    if st.session_state.debate_complete:
        # Recover persisted data
        transcript_rounds = st.session_state.transcript_rounds
        cfg = st.session_state.debate_config
        char1_name_v = cfg["char1_name"]
        char2_name_v = cfg["char2_name"]
        topic_v = cfg["topic"]

        st.markdown("---")
        st.markdown('<div class="verdict-card">', unsafe_allow_html=True)
        st.markdown("## ⚖️ The Verdict")

        # Step 1: Human vote
        st.markdown("### 🗳️ Your Vote")
        human_pick = st.radio(
            "Who won this debate?",
            [char1_name_v, char2_name_v],
            horizontal=True,
            key="human_verdict",
        )

        if st.button("⚖️ Render Judgment", type="primary"):
            # Build transcript text for the AI judge
            transcript_text = "\n".join(
                f"[{r['label']}]\n{r['text']}\n" for r in transcript_rounds
            )

            judge_prompt = (
                "You are a neutral, impartial Supreme Court Judge analyzing a debate. "
                "You must pick ONE winner based ONLY on the strength of arguments, "
                "rhetorical skill, logical consistency, and persuasive power.\n\n"
                f"DEBATE TOPIC: {topic_v}\n"
                f"DEBATERS: {char1_name_v} vs {char2_name_v}\n\n"
                f"FULL TRANSCRIPT:\n{transcript_text}\n\n"
                "INSTRUCTIONS:\n"
                f"1. Analyze the debate objectively.\n"
                f"2. Pick ONE winner: either \"{char1_name_v}\" or \"{char2_name_v}\".\n"
                f"3. Start your response with EXACTLY: WINNER: [name]\n"
                f"4. Then give a brief 2-3 sentence justification.\n"
                "Keep your total response under 100 words."
            )

            # Need AI backend for judging
            judge_ai = get_ai_backend()
            if judge_ai is None:
                st.error("AI backend not available for judging. Please check your settings.")
            else:
                st.markdown("### 🤖 AI Judge's Analysis")
                judge_placeholder = st.empty()
                judge_response = ""

                try:
                    for chunk in judge_ai.generate(judge_prompt, stream=True):
                        judge_response += chunk
                        judge_placeholder.markdown(judge_response + "▌")
                    judge_placeholder.markdown(judge_response)
                except Exception as e:
                    st.error(f"AI Judge error: {e}")
                    judge_response = ""

                # Parse AI pick from response
                ai_pick = None
                for line in judge_response.split("\n"):
                    if line.strip().upper().startswith("WINNER:"):
                        picked = line.split(":", 1)[1].strip()
                        if char1_name_v.lower() in picked.lower():
                            ai_pick = char1_name_v
                        elif char2_name_v.lower() in picked.lower():
                            ai_pick = char2_name_v
                        break

                # Fallback: search entire response for a name
                if ai_pick is None:
                    if char1_name_v.lower() in judge_response.lower():
                        ai_pick = char1_name_v
                    elif char2_name_v.lower() in judge_response.lower():
                        ai_pick = char2_name_v
                    else:
                        ai_pick = "Unknown"

                # Step 3: The 2/2 Rule
                st.markdown("### 🏆 Final Result")
                if human_pick == ai_pick:
                    result = "Unanimous Winner (2/2)"
                    st.balloons()
                    st.success(
                        f"🏆 **UNANIMOUS WINNER (2/2): {human_pick}!**\n\n"
                        f"Both the Human Judge and the AI Supreme Court agree."
                    )
                else:
                    result = "Match Draw (1/2)"
                    st.warning(
                        f"🤝 **MATCH DRAW (1/2)**\n\n"
                        f"Human voted: **{human_pick}** | AI voted: **{ai_pick}**\n\n"
                        f"The judges are divided — the debate remains unsettled!"
                    )

                st.markdown(
                    f"| Judge | Pick |\n"
                    f"|-------|------|\n"
                    f"| 🧑 Human | {human_pick} |\n"
                    f"| 🤖 AI | {ai_pick} |\n"
                    f"| **Result** | **{result}** |"
                )

                # --- Save debate with verdict ---
                verdict_data = {
                    "human_pick": human_pick,
                    "ai_pick": ai_pick,
                    "ai_reasoning": judge_response,
                    "result": result,
                }
                saved_path = save_debate(
                    char1_name_v, char2_name_v, topic_v, transcript_rounds, verdict_data
                )
                st.caption(f"💾 Debate saved to `{os.path.basename(saved_path)}`")

        st.markdown('</div>', unsafe_allow_html=True)  # close verdict-card

        # New Debate button to reset state
        if st.button("🔄 Start New Debate"):
            st.session_state.debate_complete = False
            st.session_state.transcript_rounds = []
            st.session_state.debate_config = {}
            if "human_verdict" in st.session_state:
                del st.session_state["human_verdict"]
            st.rerun()


if __name__ == "__main__":
    main()
