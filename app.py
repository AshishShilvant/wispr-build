import os
import streamlit as st
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

# Read the key safely: returns "" instead of crashing when it's missing
SARVAM_KEY = os.getenv("SARVAM_API_KEY", "").strip()
HAS_KEY = bool(SARVAM_KEY)

st.set_page_config(page_title="Jara Thamba", page_icon="✋")
st.title("✋ जरा थांबा")
st.caption("Voice Check Before You Pay")

if not HAS_KEY:
    st.warning(
        "🔑 Sarvam key not set — running in demo mode. "
        "Voice recording needs a Sarvam API key. You can still try the samples."
    )


@st.cache_resource
def get_client():
    return SarvamAI(api_subscription_key=SARVAM_KEY)


@st.cache_data(show_spinner=False)
def transcribe(audio_bytes: bytes):
    response = get_client().speech_to_text.transcribe(
        file=("recording.wav", audio_bytes, "audio/wav"),
        model="saaras:v4",
        mode="transcribe",
        language_code="mr-IN",
    )
    return response.transcript, response.language_code


st.subheader("🎙️ Speak your message")

if not HAS_KEY:
    st.info("Voice recording: key not set.")
else:
    audio = st.audio_input("Record")
    if audio is not None:
        with st.spinner("Listening..."):
            text, lang = transcribe(audio.getvalue())
        st.write(f"**You said:** {text}")
        st.caption(f"Detected language: {lang}")

        # Placeholder rule: replaced by the offline checker in the next step
        if "पिन" in text or "PIN" in text.upper():
            st.error("⚠️ जरा थांबा! हा फसवणुकीचा प्रकार आहे.")
            st.audio("audio/refund_pin_mr.mp3", autoplay=True)
        else:
            st.info("No scam pattern matched yet (placeholder rule).")