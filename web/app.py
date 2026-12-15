
"""
AskBot - Multilingual AI Assistant

Frontend: Streamlit
Backend: Flask + Gemini

Features:
- Multilingual response selection
- Automatic language mode
- Voice input with editable transcription
- Text-to-speech with Listen / Pause / Stop
- Light and dark themes
- Response length and personality selection
- Explain, summarize, examples, quizzes and interview questions
- Regenerate and retry
- Follow-up suggestions
- Markdown conversation export

Install:
pip install streamlit requests streamlit-mic-recorder
"""
import os
import base64
from datetime import datetime

import requests
import streamlit as st
import streamlit.components.v1 as components
from streamlit_mic_recorder import mic_recorder
import textwrap


# =========================================================
# CONFIGURATION
# =========================================================

try:
    API_BASE_URL = st.secrets["API_BASE_URL"]
except (KeyError, FileNotFoundError):
    API_BASE_URL = os.getenv(
        "API_BASE_URL",
        "http://127.0.0.1:5000"
    )

API = API_BASE_URL.rstrip("/") + "/api"

LANGUAGES = [
    "Auto",
    "English",
    "Hindi",
    "Marathi",
    "Hinglish",
    "Gujarati",
    "Tamil",
    "Telugu",
    "Bengali",
    "Spanish",
    "French",
]

LANG_CODES = {
    "Auto": "en-IN",
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Marathi": "mr-IN",
    "Hinglish": "hi-IN",
    "Gujarati": "gu-IN",
    "Tamil": "ta-IN",
    "Telugu": "te-IN",
    "Bengali": "bn-IN",
    "Spanish": "es-ES",
    "French": "fr-FR",
}

EXPLAIN_ACTIONS = {
    "simple": "Explain in simple language",
    "example": "Give a real-world example",
    "steps": "Explain step by step",
    "summary": "Summarize this answer",
    "quiz": "Create a short quiz",
    "interview": "Generate interview questions",
}

PROMPTS = [
    (
        "💡",
        "Explain recursion in simple language",
    ),
    (
        "💻",
        "Help me write Python code to read a CSV",
    ),
    (
        "🌐",
        "Translate 'How are you?' into Gujarati",
    ),
    (
        "🎓",
        "Explain machine learning in simple Marathi",
    ),
]


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AskBot | Multilingual AI",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# SESSION STATE
# =========================================================

state = st.session_state

DEFAULTS = {
    "messages": [],
    "busy": False,
    "error": "",
    "voice_error": "",
    "voice_note": "",
    "last_mic_id": None,
    "composer": "",
    "dark_mode": False,
}

for key, value in DEFAULTS.items():
    if key not in state:
        state[key] = value


# =========================================================
# THEME
# =========================================================

def apply_theme():
    if state.dark_mode:
        colors = {
            "bg": "#0B1020",
            "surface": "#151C30",
            "surface2": "#202943",
            "text": "#F1F5F9",
            "muted": "#A0AEC0",
            "border": "#303B57",
            "accent": "#A78BFA",
            "user": "#292344",
            "shadow": "rgba(0,0,0,0.25)",
        }
    else:
        colors = {
            "bg": "#F7F8FC",
            "surface": "#FFFFFF",
            "surface2": "#F0EDFF",
            "text": "#1E1B35",
            "muted": "#74718B",
            "border": "#E5E3F0",
            "accent": "#7355E6",
            "user": "#F0EDFF",
            "shadow": "rgba(35,25,80,0.06)",
        }

    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: BG;
        --surface: SURFACE;
        --surface2: SURFACE2;
        --text: TEXT;
        --muted: MUTED;
        --border: BORDER;
        --accent: ACCENT;
        --user: USER;
        --shadow: SHADOW;
        --gradient: linear-gradient(135deg, #8B5CF6, #3B82F6);
    }

    .stApp {
        background: var(--bg);
        color: var(--text);
        font-family: Inter, sans-serif;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1050px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    [data-testid="stSidebar"] {
        background: var(--surface);
        border-right: 1px solid var(--border);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    footer {
        visibility: hidden;
    }

    #MainMenu {
        visibility: hidden;
    }

    .stApp p,
    .stApp li,
    .stApp label,
    .stApp h1,
    .stApp h2,
    .stApp h3 {
        color: var(--text);
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        color: var(--muted) !important;
    }

    hr {
        border-color: var(--border) !important;
    }

    /* BRAND */

    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 30px;
        font-weight: 800;
        letter-spacing: -1px;
        color: var(--text);
    }

    .brand-icon {
        width: 46px;
        height: 46px;
        display: flex;
        justify-content: center;
        align-items: center;
        border-radius: 15px;
        color: white;
        font-size: 24px;
        background: var(--gradient);
        box-shadow: 0 6px 18px rgba(99,102,241,.25);
    }

    .tagline {
        color: var(--muted);
        margin: 5px 0 20px 58px;
        font-size: 13px;
    }

    .section-label {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: var(--muted);
        margin: 8px 0;
    }

    /* HERO */

    .hero {
        padding: 38px 34px;
        margin: 24px 0;
        border: 1px solid var(--border);
        border-radius: 25px;
        background:
            radial-gradient(circle at 90% 5%, rgba(139,92,246,.20), transparent 40%),
            radial-gradient(circle at 5% 100%, rgba(59,130,246,.12), transparent 40%),
            var(--surface);
        box-shadow: 0 8px 30px var(--shadow);
    }

    .hero-tag {
        display: inline-block;
        padding: 7px 13px;
        border-radius: 50px;
        font-size: 12px;
        font-weight: 700;
        color: var(--accent);
        background: var(--surface2);
        margin-bottom: 18px;
    }

    .hero h1 {
        font-size: clamp(30px, 5vw, 48px);
        line-height: 1.15;
        font-weight: 800;
        letter-spacing: -1.5px;
        margin: 0 0 14px 0;
        background: var(--gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero p {
        color: var(--muted);
        font-size: 15px;
        line-height: 1.8;
        max-width: 650px;
    }

    .language-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 20px;
    }

    .language-chip {
        padding: 7px 12px;
        border-radius: 30px;
        background: var(--surface2);
        color: var(--text);
        font-size: 12px;
        font-weight: 600;
        border: 1px solid var(--border);
    }

    /* STATUS */

    .status {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 12px;
        border: 1px solid var(--border);
        border-radius: 30px;
        background: var(--surface2);
        font-size: 12px;
        font-weight: 600;
        color: var(--text);
    }

    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #22C55E;
    }

    .status-offline .status-dot {
        background: #EF4444;
    }

    /* BUTTONS */

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 12px;
        min-height: 42px;
        border: 1px solid var(--border);
        background: var(--surface);
        color: var(--text);
        font-weight: 600;
        transition: .2s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        border-color: var(--accent);
        color: var(--accent);
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background: var(--gradient);
        border: none;
        color: white;
    }

    /* INPUTS */

    .stTextInput input {
        min-height: 46px;
        border-radius: 13px;
        border: 1px solid var(--border);
        background: var(--surface);
        color: var(--text);
    }

    [data-baseweb="select"] > div {
        background: var(--surface);
        border-color: var(--border);
        border-radius: 12px;
        color: var(--text);
    }

    /* CHAT */

    [data-testid="stChatMessage"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 16px;
        margin-bottom: 12px;
        box-shadow: 0 3px 12px var(--shadow);
    }

    /* PROMPT CARDS */

    .st-key-prompt-cards .stButton > button {
        min-height: 76px;
        text-align: left;
        justify-content: flex-start;
        white-space: normal;
        padding: 12px 15px;
    }

    /* VOICE / COMPOSER */

    .composer-box {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 17px;
        padding: 12px;
        box-shadow: 0 5px 20px var(--shadow);
    }

    [data-testid="stForm"] {
        border: none;
        padding: 0;
    }

    [data-testid="stFormSubmitButton"] button {
        min-height: 46px;
        border-radius: 13px;
    }

    @media(max-width: 640px) {
        .hero {
            padding: 25px 18px;
        }

        .brand {
            font-size: 25px;
        }
    }
    </style>
    """

    for key, value in colors.items():
        css = css.replace(key.upper(), value)

    st.markdown(css, unsafe_allow_html=True)


apply_theme()


# =========================================================
# HELPERS
# =========================================================

def current_time():
    return datetime.now().strftime("%I:%M %p")


def render_html(content):
    st.html(textwrap.dedent(content).strip())


# =========================================================
# BACKEND CONNECTION
# =========================================================

@st.cache_data(ttl=10, show_spinner=False)
def backend_online():
    try:
        response = requests.get(
            API + "/health",
            timeout=3,
        )
        return response.ok
    except requests.RequestException:
        return False


def friendly_error(status, raw=""):
    raw = str(raw or "").lower()

    if status == 429 or "quota" in raw or "rate limit" in raw:
        return (
            "The AI usage limit has been reached. "
            "Please wait a little and try again."
        )

    if status == 503 or "503" in raw or "unavailable" in raw:
        return (
            "The AI service is temporarily busy. "
            "Please wait a few seconds and retry."
        )

    if status == 504:
        return "The request timed out. Please try again."

    if status >= 500:
        return "The backend encountered an error. Please retry."

    return raw[:250] if raw else "Something went wrong."


def api_call(path, **kwargs):
    try:
        response = requests.post(
            API + path,
            timeout=90,
            **kwargs,
        )

    except requests.Timeout:
        raise RuntimeError(
            "The request took too long. Please try again."
        )

    except requests.RequestException:
        raise RuntimeError(
            "Cannot connect to AskBot backend. "
            "Please check whether Flask is running."
        )

    try:
        data = response.json()
    except ValueError:
        raise RuntimeError(
            friendly_error(response.status_code)
        )

    if not isinstance(data, dict):
        raise RuntimeError(
            "Unexpected response received from backend."
        )

    if not response.ok:
        message = data.get("error") or data.get("message") or ""
        raise RuntimeError(
            friendly_error(response.status_code, message)
        )

    return data


# =========================================================
# CHAT CALLBACKS
# =========================================================

def ask(message, mode=None):
    message = (message or "").strip()

    if not message or state.busy:
        return

    state.messages.append({
        "role": "user",
        "text": message,
        "mode": mode,
        "time": current_time(),
    })

    state.busy = True
    state.error = ""


def send_message():
    message = (state.get("composer") or "").strip()

    if not message or state.busy:
        return

    ask(message)

    state.composer = ""
    state.voice_error = ""
    state.voice_note = ""


def regenerate():
    if state.busy or not state.messages:
        return

    if state.messages[-1]["role"] == "assistant":
        state.messages.pop()

    if state.messages and state.messages[-1]["role"] == "user":
        state.busy = True
        state.error = ""


def retry():
    if state.busy:
        return

    if state.messages and state.messages[-1]["role"] == "user":
        state.busy = True
        state.error = ""


def clear_chat():
    state.messages = []
    state.busy = False
    state.error = ""
    state.voice_error = ""
    state.voice_note = ""
    state.composer = ""
    state.last_mic_id = None


# =========================================================
# VOICE INPUT
# =========================================================

def microphone_callback():
    audio = state.get("askbot_mic_output")

    if not audio:
        return

    audio_id = audio.get("id")

    if audio_id is None or audio_id == state.last_mic_id:
        return

    state.last_mic_id = audio_id

    audio_bytes = audio.get("bytes")

    if not audio_bytes:
        state.voice_error = "No audio was recorded. Please try again."
        state.voice_note = ""
        return

    try:
        result = api_call(
            "/transcribe",
            files={
                "audio": (
                    "voice.wav",
                    audio_bytes,
                    "audio/wav",
                )
            },
        )

        transcript = (result.get("text") or "").strip()

        if transcript:
            state.composer = transcript
            state.voice_error = ""
            state.voice_note = (
                "Transcription ready. Review or edit it before sending."
            )
        else:
            state.voice_error = (
                "No speech was detected. Please record again."
            )
            state.voice_note = ""

    except RuntimeError as error:
        state.voice_error = str(error)
        state.voice_note = ""

    except Exception:
        state.voice_error = (
            "Voice transcription failed unexpectedly."
        )
        state.voice_note = ""


# =========================================================
# TEXT TO SPEECH
# =========================================================

TTS_HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
body {
    margin: 3px;
    font-family: Arial, sans-serif;
    background: transparent;
}
button {
    border: 1px solid ACCENT;
    background: transparent;
    color: ACCENT;
    padding: 7px 14px;
    margin-right: 5px;
    border-radius: 25px;
    cursor: pointer;
    font-size: 12px;
    font-weight: 600;
}
button:hover {
    background: ACCENT;
    color: white;
}
#status {
    font-size: 12px;
    color: MUTED;
}
</style>
</head>

<body>

<button onclick="play()">▶ Listen</button>
<button onclick="pause()">Ⅱ Pause / Resume</button>
<button onclick="stop()">■ Stop</button>
<span id="status"></span>

<script>
const decode = value => new TextDecoder().decode(
    Uint8Array.from(atob(value), c => c.charCodeAt(0))
);

const answer = decode("TEXT");
const lang = decode("LANG");

const synth = window.speechSynthesis;
const status = document.getElementById("status");

function say(message) {
    status.textContent = message;
}

function findVoice() {
    const voices = synth.getVoices();
    const language = lang.toLowerCase();
    const prefix = language.split("-")[0];

    return (
        voices.find(v => v.lang.toLowerCase() === language) ||
        voices.find(v => v.lang.toLowerCase().startsWith(prefix))
    );
}

function play() {
    if (!synth) {
        say("Speech synthesis is not supported.");
        return;
    }

    if (synth.paused) {
        synth.resume();
        say("Playing...");
        return;
    }

    synth.cancel();

    const voice = findVoice();

    if (!voice) {
        say("No suitable voice installed for " + lang);
        return;
    }

    const cleanText = answer
        .replace(/```[\s\S]*?```/g, " code block ")
        .replace(/[*#`_>|]/g, "");

    const utterance = new SpeechSynthesisUtterance(cleanText);

    utterance.voice = voice;
    utterance.lang = voice.lang;
    utterance.rate = 1;
    utterance.pitch = 1;

    utterance.onstart = () => say("Playing: " + voice.name);
    utterance.onend = () => say("Finished");
    utterance.onerror = () => say("Speech playback failed.");

    synth.speak(utterance);
}

function pause() {
    if (!synth) return;

    if (synth.speaking && !synth.paused) {
        synth.pause();
        say("Paused");
    } else if (synth.paused) {
        synth.resume();
        say("Playing...");
    }
}

function stop() {
    if (!synth) return;

    synth.cancel();
    say("Stopped");
}

if (synth) {
    synth.getVoices();
    synth.onvoiceschanged = () => synth.getVoices();
}
</script>

</body>
</html>
"""


def speech_controls(answer, language):
    def encode(value):
        return base64.b64encode(
            value.encode("utf-8")
        ).decode("ascii")

    if not language:
        language = "en-IN"

    accent = "#A78BFA" if state.dark_mode else "#7355E6"
    muted = "#A0AEC0" if state.dark_mode else "#74718B"

    page = (
        TTS_HTML
        .replace("TEXT", encode(answer))
        .replace("LANG", encode(language))
        .replace("ACCENT", accent)
        .replace("MUTED", muted)
    )

    components.html(
        page,
        height=48,
        scrolling=False,
    )


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    render_html("""
        <div class="brand">
            <div class="brand-icon">अ</div>
            <div>AskBot</div>
        </div>
        <div class="tagline">
            One AI. Every language. Every voice.
        </div>
    """)

    if backend_online():
        render_html("""
            <div class="status">
                <span class="status-dot"></span>
                Backend connected
            </div>
        """)
    else:
        render_html("""
            <div class="status status-offline">
                <span class="status-dot"></span>
                Backend offline
            </div>
        """)

    st.divider()

    render_html('<div class="section-label">Appearance</div>')

    st.toggle(
        "Dark mode",
        key="dark_mode",
    )

    st.divider()

    render_html('<div class="section-label">Language settings</div>')

    language = st.selectbox(
        "Response language",
        LANGUAGES,
        index=0,
        help=(
            "Auto follows the language of your question. "
            "Choose a language to request replies in that language."
        ),
        key="language",
    )

    st.caption(
        "You can also switch languages naturally while chatting."
    )

    st.divider()

    render_html('<div class="section-label">Response preferences</div>')

    length = st.select_slider(
        "Answer length",
        options=["Short", "Balanced", "Detailed"],
        value="Balanced",
        key="length",
    )

    tone = st.selectbox(
        "Assistant personality",
        ["Friendly", "Professional", "Simple"],
        key="tone",
    )

    st.divider()

    render_html('<div class="section-label">Conversation tools</div>')

    conversation = "# AskBot Conversation\n\n"

    for message in state.messages:
        speaker = (
            "You"
            if message["role"] == "user"
            else "AskBot"
        )

        conversation += (
            f"## {speaker} — {message['time']}\n\n"
            f"{message['text']}\n\n"
        )

    st.download_button(
        "⬇ Download conversation",
        data=conversation,
        file_name="askbot-conversation.md",
        mime="text/markdown",
        use_container_width=True,
        disabled=not state.messages,
    )

    with st.popover(
        "🗑 Clear conversation",
        use_container_width=True,
    ):
        st.write(
            "Are you sure you want to delete this conversation?"
        )

        st.button(
            "Yes, clear chat",
            on_click=clear_chat,
            type="primary",
            use_container_width=True,
            key="clear_confirm",
        )

    st.divider()

    st.caption("Powered by Gemini AI")
    st.caption("Voice playback uses your browser's installed voices.")


# =========================================================
# MAIN HEADER
# =========================================================

render_html("""
    <div class="brand">
        <div class="brand-icon">अ</div>
        <div>AskBot</div>
    </div>
    <div class="tagline">
        One AI. Every language. Every voice. Every question.
    </div>
""")


# =========================================================
# WELCOME SCREEN
# =========================================================

if not state.messages:

    language_chips = "".join(
        f'<span class="language-chip">{item}</span>'
        for item in LANGUAGES[1:]
    )

    render_html(f"""
        <div class="hero">
            <div class="hero-tag">
                ✨ MULTILINGUAL AI ASSISTANT
            </div>

            <h1>
                Ask anything.<br>
                In any language.
            </h1>

            <p>
                Meet your personal AI assistant. Type or speak naturally,
                get clear answers, switch languages and learn something new.
                You can even listen to the answers.
            </p>

            <div class="language-chips">
                {language_chips}
            </div>
        </div>
    """)

    render_html(
        '<div class="section-label">Start a conversation</div>'
    )

    with st.container(key="prompt-cards"):

        columns = st.columns(2)

        for index, (emoji, prompt) in enumerate(PROMPTS):
            with columns[index % 2]:
                st.button(
                    f"{emoji}  {prompt}",
                    key=f"prompt_{index}",
                    use_container_width=True,
                    on_click=ask,
                    args=(prompt,),
                )


# =========================================================
# CHAT HISTORY
# =========================================================

last_index = len(state.messages) - 1

for index, message in enumerate(state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["text"])

        speaker = (
            "You"
            if message["role"] == "user"
            else "AskBot"
        )

        st.caption(
            f"{speaker} · {message['time']}"
        )

        if message["role"] == "assistant":

            speech_controls(
                message["text"],
                message.get("lang")
                or LANG_CODES.get(language, "en-IN"),
            )

            if index == last_index and not state.busy:

                col1, col2 = st.columns(2)

                with col1:
                    st.button(
                        "↻ Regenerate",
                        key=f"regenerate_{index}",
                        on_click=regenerate,
                        use_container_width=True,
                    )

                with col2:
                    with st.popover(
                        "✨ Explain my answer",
                        use_container_width=True,
                    ):
                        for mode, label in EXPLAIN_ACTIONS.items():
                            st.button(
                                label,
                                key=f"explain_{mode}_{index}",
                                on_click=ask,
                                args=(label, mode),
                                use_container_width=True,
                            )

                followups = message.get("followups") or []

                if followups:
                    st.caption("Continue learning")

                    for number, question in enumerate(followups):
                        st.button(
                            f"↗ {question}",
                            key=f"followup_{index}_{number}",
                            on_click=ask,
                            args=(question,),
                            use_container_width=True,
                        )


# =========================================================
# GENERATE AI RESPONSE
# =========================================================

if (
    state.busy
    and state.messages
    and state.messages[-1]["role"] == "user"
):

    last_message = state.messages[-1]

    payload = {
        "history": [
            {
                "role": message["role"],
                "text": message["text"],
            }
            for message in state.messages
        ],
        "language": language,
        "length": length,
        "tone": tone,
        "mode": last_message.get("mode"),
    }

    endpoint = (
        "/explain"
        if last_message.get("mode")
        else "/chat"
    )

    success = False

    try:
        with st.chat_message("assistant"):

            with st.spinner("AskBot is thinking..."):
                result = api_call(
                    endpoint,
                    json=payload,
                )

        reply = (result.get("reply") or "").strip()

        if not reply:
            raise RuntimeError(
                "AskBot returned an empty response. Please retry."
            )

        state.messages.append({
            "role": "assistant",
            "text": reply,
            "lang": result.get("lang")
            or LANG_CODES.get(language, "en-IN"),
            "followups": result.get("followups") or [],
            "time": current_time(),
        })

        success = True
        state.error = ""

    except RuntimeError as error:
        state.error = str(error)

    except Exception:
        state.error = (
            "An unexpected error occurred. Please try again."
        )

    finally:
        state.busy = False

    if success:
        st.rerun()


# =========================================================
# ERROR HANDLING
# =========================================================

if state.error:

    st.error(state.error)

    if (
        state.messages
        and state.messages[-1]["role"] == "user"
    ):
        st.button(
            "↻ Retry last question",
            on_click=retry,
            key="retry_button",
        )


# =========================================================
# VOICE AND MESSAGE COMPOSER
# =========================================================

st.divider()

if state.voice_error:
    st.error(state.voice_error)

elif state.voice_note:
    st.info(state.voice_note)


st.markdown(
    '<div class="section-label">Your message</div>',
    unsafe_allow_html=True,
)

col_mic, col_input = st.columns(
    [1, 9],
    vertical_alignment="center",
)

with col_mic:

    mic_recorder(
        start_prompt="🎙️",
        stop_prompt="⏹",
        just_once=True,
        use_container_width=True,
        format="wav",
        callback=microphone_callback,
        key="askbot_mic",
    )


with col_input:

    with st.form(
        "composer_form",
        clear_on_submit=False,
    ):

        text_col, send_col = st.columns(
            [8, 1.4],
            vertical_alignment="center",
        )

        with text_col:

            st.text_input(
                "Message",
                key="composer",
                placeholder="Type your question here...",
                label_visibility="collapsed",
                max_chars=8000,
                disabled=state.busy,
            )

        with send_col:

            st.form_submit_button(
                "➤ Send",
                type="primary",
                use_container_width=True,
                on_click=send_message,
                disabled=state.busy,
            )


st.caption(
    "🎙️ Record → Stop → Review transcription → Send. "
    "Your voice transcription is not sent automatically."
)

st.caption(
    "AskBot can make mistakes. Verify important information."
)
