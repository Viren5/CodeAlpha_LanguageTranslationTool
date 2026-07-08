"""
 Translation Tool - Streamlit Translator
- Auto-translate as you type
- Voice input via browser's Web Speech API
- Text-to-speech Listen button on BOTH sides
- Copy button on BOTH sides
- 15 language support
- Professional website look with branded header & footer

Requirements:
    pip install streamlit deep-translator gTTS streamlit-mic-recorder

Run:
    streamlit run app.py
"""

import io
import json
from datetime import datetime
import streamlit as st
import streamlit.components.v1 as components
import requests
from gtts import gTTS
from streamlit_mic_recorder import speech_to_text as stt_widget

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="Instant Translator",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------- Branding ----------------
APP_NAME = "Instant Translator"
APP_TAGLINE = "Break language barriers instantly."
DEVELOPER_NAME = "Virenkumar"
DEVELOPER_TITLE = "Backend Developer"
CURRENT_YEAR = datetime.now().year

# ---------------- Languages (15) ----------------
LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "Bengali": "bn",
    "Tamil": "ta",
    "Telugu": "te",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Urdu": "ur",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Chinese (Simplified)": "zh-CN",
    "Japanese": "ja",
    "Arabic": "ar",
}
LANG_NAMES = list(LANGUAGES.keys())

SPEECH_CODES = {
    "English": "en-US", "Hindi": "hi-IN", "Marathi": "mr-IN",
    "Bengali": "bn-IN", "Tamil": "ta-IN", "Telugu": "te-IN",
    "Gujarati": "gu-IN", "Punjabi": "pa-IN", "Urdu": "ur-PK",
    "Spanish": "es-ES", "French": "fr-FR", "German": "de-DE",
    "Chinese (Simplified)": "zh-CN", "Japanese": "ja-JP", "Arabic": "ar-SA",
}

TTS_CODES = dict(LANGUAGES)

# ---------------- Session State ----------------
DEFAULTS = {
    "source_lang": "English",
    "target_lang": "Hindi",
    "source_text": "",
    "translated_text": "",
    "widget_version": 0,
    "stt_counter": 0,
    "last_stt_text": "",
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ---------------- Global CSS ----------------
st.markdown(
    """
    <style>
    /* Hide Streamlit default chrome for a cleaner website feel */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1rem;
        max-width: 1200px;
    }

    /* ---------- Navbar ---------- */
    .navbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 14px 24px;
        background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 50%, #ec4899 100%);
        border-radius: 12px;
        margin-bottom: 24px;
        box-shadow: 0 4px 14px rgba(79, 70, 229, 0.25);
        flex-wrap: wrap;
        gap: 12px;
    }
    .navbar-left {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .navbar-logo {
        font-size: 28px;
        line-height: 1;
    }
    .navbar-title {
        color: #ffffff;
        font-size: 22px;
        font-weight: 700;
        letter-spacing: 0.3px;
        margin: 0;
    }
    .navbar-tagline {
        color: rgba(255, 255, 255, 0.85);
        font-size: 13px;
        margin: 0;
    }
    .navbar-right {
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .nav-link {
        color: #ffffff;
        text-decoration: none;
        font-size: 14px;
        font-weight: 500;
        opacity: 0.9;
    }
    .nav-link:hover {
        opacity: 1;
        text-decoration: underline;
    }
    .nav-badge {
        background: rgba(255, 255, 255, 0.2);
        color: #ffffff;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }

    /* ---------- Buttons ---------- */
    div.stButton > button {
        height: 40px;
        padding: 0 12px;
        border-radius: 8px;
        font-size: 14px;
        line-height: 1;
        font-weight: 500;
        transition: all 0.15s;
    }
    div.stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
    }
    iframe { margin-top: 0 !important; }
    div[data-testid="stTextArea"] { margin-bottom: 4px; }

    /* Right-side translation display box - match text_area behavior */
    .translation-box {
        width: 100%;
        height: 250px;
        background: #f3f4f6;
        border-radius: 8px;
        padding: 12px;
        font-size: 14px;
        overflow-y: auto;
        border: 1px solid rgba(49, 51, 63, 0.2);
        box-sizing: border-box;
        white-space: pre-wrap;
        word-wrap: break-word;
        margin-bottom: 17px;
    }

    /* Mobile responsive */
    @media (max-width: 768px) {
        .navbar { flex-direction: column; text-align: center; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------- Helper Functions ----------------
def translate(text, src, tgt):
    if not text or not text.strip():
        return ""
    if src == tgt:
        return text
    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl": LANGUAGES[src],
            "tl": LANGUAGES[tgt],
            "dt": "t",
            "q": text,
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        translated = "".join(part[0] for part in data[0] if part[0])
        return translated or ""
    except Exception as e:
        st.error(f"Translation error: {e}")
        return ""


def text_to_speech(text, lang_name):
    if not text or not text.strip():
        return None
    try:
        tts = gTTS(text=text, lang=TTS_CODES.get(lang_name, "en"))
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        return buf.read()
    except Exception as e:
        st.warning(f"Cannot generate audio for {lang_name}: {e}")
        return None


def copy_button(text_to_copy, key):
    safe_text = json.dumps(text_to_copy if text_to_copy else "")
    is_disabled = not (text_to_copy and text_to_copy.strip())
    disabled_attr = "disabled" if is_disabled else ""
    opacity = "0.4" if is_disabled else "1"
    cursor = "not-allowed" if is_disabled else "pointer"

    html = f"""
    <style>
      html, body {{ margin: 0; padding: 0; }}
      .copy-btn {{
          width: 100%;
          height: 40px;
          padding: 0 12px;
          border: 1px solid rgba(49, 51, 63, 0.2);
          border-radius: 8px;
          background: #ffffff;
          color: #31333F;
          cursor: {cursor};
          font-size: 14px;
          font-weight: 500;
          font-family: 'Source Sans Pro', -apple-system, BlinkMacSystemFont, sans-serif;
          line-height: 1;
          opacity: {opacity};
          display: inline-flex;
          align-items: center;
          justify-content: center;
          box-sizing: border-box;
          transition: all 0.15s;
      }}
      .copy-btn:hover:not(:disabled) {{
          border-color: #7c3aed;
          color: #7c3aed;
          transform: translateY(-1px);
          box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
      }}
      .copy-btn:active:not(:disabled) {{
          background: #f0f2f6;
          transform: translateY(0);
      }}
    </style>
    <button id="btn_{key}" class="copy-btn" {disabled_attr} onclick='
        navigator.clipboard.writeText({safe_text}).then(function() {{
            var b = document.getElementById("btn_{key}");
            var old = b.innerHTML;
            b.innerHTML = "✓ Copied";
            setTimeout(function() {{ b.innerHTML = old; }}, 1200);
        }}).catch(function(err) {{
            alert("Copy failed: " + err);
        }});
    '>📋 Copy</button>
    """
    components.html(html, height=42)


def do_swap():
    st.session_state.source_lang, st.session_state.target_lang = (
        st.session_state.target_lang,
        st.session_state.source_lang,
    )
    st.session_state.source_text, st.session_state.translated_text = (
        st.session_state.translated_text,
        st.session_state.source_text,
    )
    st.session_state.widget_version += 1
    st.session_state.stt_counter += 1
    st.session_state.last_stt_text = ""


# ============================================================
# NAVBAR
# ============================================================
st.markdown(
    f"""
    <div class="navbar">
        <div class="navbar-left">
            <div class="navbar-logo">🌐</div>
            <div>
                <p class="navbar-title">{APP_NAME}</p>
                <p class="navbar-tagline">{APP_TAGLINE}</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# MAIN TRANSLATOR UI
# ============================================================

# ---- Row 1: language selectors + swap ----
lc1, lc2, lc3 = st.columns([5, 1, 5])

with lc1:
    new_src = st.selectbox(
        "From language",
        LANG_NAMES,
        index=LANG_NAMES.index(st.session_state.source_lang),
        key=f"src_lang_v{st.session_state.widget_version}",
        label_visibility="collapsed",
    )

with lc2:
    st.write("")
    st.button(
        "⇄",
        on_click=do_swap,
        use_container_width=True,
        help="Swap languages",
    )

with lc3:
    new_tgt = st.selectbox(
        "To language",
        LANG_NAMES,
        index=LANG_NAMES.index(st.session_state.target_lang),
        key=f"tgt_lang_v{st.session_state.widget_version}",
        label_visibility="collapsed",
    )

# Detect language change
lang_changed = False
if new_src != st.session_state.source_lang:
    st.session_state.source_lang = new_src
    lang_changed = True
if new_tgt != st.session_state.target_lang:
    st.session_state.target_lang = new_tgt
    lang_changed = True

if lang_changed and st.session_state.source_text.strip():
    st.session_state.translated_text = translate(
        st.session_state.source_text,
        st.session_state.source_lang,
        st.session_state.target_lang,
    )

# ---- Row 2: Text boxes side by side ----
tc1, tc2, tc3 = st.columns([5, 1, 5])

with tc1:
    new_text = st.text_area(
        "Source text",
        value=st.session_state.source_text,
        height=250,
        key=f"src_text_v{st.session_state.widget_version}",
        placeholder=f"Type or paste {st.session_state.source_lang} text here...",
        label_visibility="collapsed",
    )
    st.session_state.source_text = new_text

    b_mic, b_translate, b_listen, b_copy = st.columns(4)

    with b_mic:
        mic_lang = SPEECH_CODES.get(st.session_state.source_lang, "en-US")
        recognized = stt_widget(
            language=mic_lang,
            start_prompt="🎤 Speak",
            stop_prompt="⏹️ Stop",
            just_once=True,
            use_container_width=True,
            key=f"stt_v{st.session_state.stt_counter}",
        )

        if recognized and recognized != st.session_state.last_stt_text:
            st.session_state.last_stt_text = recognized
            st.session_state.source_text = recognized
            st.session_state.translated_text = translate(
                recognized,
                st.session_state.source_lang,
                st.session_state.target_lang,
            )
            st.session_state.widget_version += 1
            st.session_state.stt_counter += 1
            st.rerun()

    with b_translate:
        if st.button("🌐 Translate", use_container_width=True, key="translate_btn"):
            st.session_state.translated_text = translate(
                st.session_state.source_text,
                st.session_state.source_lang,
                st.session_state.target_lang,
            )
            st.rerun()

    with b_listen:
        speak_src_clicked = st.button(
            "🔊 Listen",
            key="speak_src_btn",
            use_container_width=True,
            disabled=not st.session_state.source_text.strip(),
        )

    with b_copy:
        copy_button(st.session_state.source_text, key="src_copy")

    if speak_src_clicked and st.session_state.source_text.strip():
        with st.spinner("Loading audio..."):
            src_audio = text_to_speech(
                st.session_state.source_text, st.session_state.source_lang
            )
        if src_audio:
            st.audio(src_audio, format="audio/mp3", autoplay=True)

with tc2:
    pass

with tc3:
    st.markdown(
        f'<div class="translation-box">{st.session_state.translated_text}</div>',
        unsafe_allow_html=True,
    )

    r_sp1, r_sp2, r_listen, r_copy = st.columns(4)

    with r_sp1:
        pass
    with r_sp2:
        pass

    with r_listen:
        speak_tgt_clicked = st.button(
            "🔊 Listen",
            key="speak_tgt_btn",
            use_container_width=True,
            disabled=not st.session_state.translated_text.strip(),
        )

    with r_copy:
        copy_button(st.session_state.translated_text, key="tgt_copy")

    if speak_tgt_clicked and st.session_state.translated_text.strip():
        with st.spinner("Loading audio..."):
            tgt_audio = text_to_speech(
                st.session_state.translated_text, st.session_state.target_lang
            )
        if tgt_audio:
            st.audio(tgt_audio, format="audio/mp3", autoplay=True)


# ============================================================
# SIMPLE CREDIT LINE
# ============================================================
st.markdown(
    f"""
    <div style="
        text-align: center;
        padding: 20px 0 10px 0;
        margin-top: 30px;
        border-top: 1px solid #e2e8f0;
        color: #64748b;
        font-size: 13px;
    ">
        © {CURRENT_YEAR} {APP_NAME} · Developed
        <span style="color:#ec4899;">♥</span> by
        <strong style="color:#334155;">{DEVELOPER_NAME}</strong>
    </div>
    """,
    unsafe_allow_html=True,
)