import os
import streamlit as st
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

st.set_page_config(page_title="Voice skeleton", page_icon="🎙️")
st.title("🎙️ Voice skeleton")
st.write("Press the mic, speak, then stop.")


@st.cache_resource
def get_client():
    # Create the Sarvam client once, not on every rerun
    return SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])


@st.cache_data(show_spinner=False)
def transcribe(audio_bytes: bytes):
    # Same recording = cached result = no repeat API charge
    response = get_client().speech_to_text.transcribe(
        file=("recording.wav", audio_bytes, "audio/wav"),
        model="saaras:v4",
        mode="transcribe",
        language_code="mr-IN",
    )
    return response.transcript, response.language_code


audio = st.audio_input("Record")

if audio is not None:
    st.audio(audio)
    with st.spinner("Listening..."):
        text, lang = transcribe(audio.getvalue())
    st.subheader("You said:")
    st.write(text)
    st.caption(f"Detected language: {lang}")
    
    # --- Reply (placeholder rule; the real classifier comes in Round 2) ---
    if "पिन" in text or "PIN" in text.upper():
        st.error("⚠️ जरा थांबा! हा फसवणुकीचा प्रकार आहे.")
        st.audio("audio/refund_pin_mr.mp3", autoplay=True)
    else:
        st.info("No scam pattern matched yet (placeholder rule).")