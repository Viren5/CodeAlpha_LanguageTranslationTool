import streamlit as st
import streamlit.components.v1 as components
from deep_translator import GoogleTranslator
from gtts import gTTS

st.markdown(
    "<h1 style='text-align:center;'>🌍 AI Language Translator</h1>",
    unsafe_allow_html=True
)

text = st.text_area("Enter Text")
st.write(f"Characters: {len(text)}")

languages = {
    "English": "en",
    "Hindi": "hi",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Italian": "it",
    "Japanese": "ja",
    "Korean": "ko",
    "Chinese": "zh-CN",
    "Arabic": "ar"
}

source_language = st.selectbox(
    "Select Source Language",
    list(languages.keys())
)

target_language = st.selectbox(
    "Select Target Language",
    list(languages.keys())
)

if st.button("Translate"):

    if text.strip() == "":
        st.warning("Please enter some text")

    else:
        translated_text = GoogleTranslator(
            source=languages[source_language],
            target=languages[target_language]
        ).translate(text)
        tts = gTTS(text=translated_text, lang=languages[target_language])
        tts.save("translated_audio.mp3")

        st.subheader("Translated Text")

        st.text_area(
            "Translation Result",
            translated_text,
            height=150
        )
        with open("translated_audio.mp3", "rb") as audio_file:
            audio_bytes = audio_file.read()

        st.audio(audio_bytes, format="audio/mp3")
        components.html(
        f"""
        <button onclick="navigator.clipboard.writeText(`{translated_text}`)">
        📋 Copy Translation
        </button>
        """,
        height=50,
        )
        st.markdown("---")
        st.write("Developed by Viren | CodeAlpha AI Internship Project")