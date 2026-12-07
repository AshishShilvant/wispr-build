import os
import streamlit as st
from dotenv import load_dotenv
from sarvamai import SarvamAI

from checker import classify, SCAM, SUSPICIOUS, LIKELY_SAFE, RETRY
from content import SAMPLES, SAMPLES_DIR, get_reply

load_dotenv()
SARVAM_KEY = os.getenv("SARVAM_API_KEY", "").strip()
HAS_KEY = bool(SARVAM_KEY)

st.set_page_config(page_title="Jara Thamba", page_icon="✋")
st.title("✋ जरा थांबा")
st.caption("Voice Check Before You Pay: a Marathi-first UPI scam check")

if not HAS_KEY:
    st.warning(
        "🔑 Sarvam key not set — running in demo mode. "
        "Voice recording needs a Sarvam API key. You can still try the samples below."
    )

# How each verdict looks on screen: (Streamlit box function, heading)
VERDICT_UI = {
    SCAM: (st.error, "🛑 Scam pattern found"),
    SUSPICIOUS: (st.warning, "⚠️ Be careful: this is not clear"),
    LIKELY_SAFE: (st.success, "✅ No scam signs found"),
    RETRY: (st.info, "🎙️ Please try again"),
}


def show_result(transcript: str, autoplay_reply: bool):
    """Check the message, then show and play Jara Thamba's reply."""
    result = classify(transcript)
    box, heading = VERDICT_UI[result.verdict]
    reply_text, reply_audio = get_reply(result.category, result.language)

    box(f"**{heading}**\n\n{reply_text}")
    if reply_audio:
        st.audio(str(reply_audio), autoplay=autoplay_reply)
    else:
        st.caption("Reply audio not available for this case yet.")
        # Confirmed scam pattern: show where to report if money is already lost
    if result.verdict == SCAM:
        if result.language == "hinglish":
            st.markdown("**Agar aapke account se paise pehle hi chale gaye hain, to turant 1930 par call karein** "
                        "(National Cyber Crime Helpline) ya cybercrime.gov.in par shikayat karein.")
        else:
            st.markdown("**जर तुमच्या खात्यामधून पैसे आधीच गेले असतील, तर लगेच 1930 वर फोन करा** "
                        "(राष्ट्रीय सायबर हेल्पलाइन) किंवा cybercrime.gov.in वर तक्रार करा.")
        c1, c2 = st.columns(2)
        c1.badge("**1930**", icon="📞", color="red", help="National Cyber Crime Helpline")
        c2.link_button("🌐 cybercrime.gov.in", "https://cybercrime.gov.in")
    why = ", ".join(result.matched) if result.matched else "no risky words"
    st.caption(f"Category: {result.category} · Language: {result.language} · Matched: {why}")


# ---------- Try a sample (works without any key) ----------
st.subheader("🎧 Try a sample")
st.caption("Hear how someone might describe a suspicious message, then see how Jara Thamba replies.")

clicked = None
cols = st.columns(2)
for i, sample in enumerate(SAMPLES):
    if cols[i % 2].button(sample["label"], key=f"sample_{i}"):
        clicked = i

if clicked is not None:
    sample = SAMPLES[clicked]
    st.markdown(f"**They said:** {sample['transcript']}")
    st.audio(str(SAMPLES_DIR / sample["file"]), autoplay=True)
    st.markdown("**▶ Then play Jara Thamba's reply:**")
    show_result(sample["transcript"], autoplay_reply=False)

st.divider()


# ---------- Speak your own message (needs the Sarvam key) ----------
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
        try:
            with st.spinner("Listening..."):
                text, lang = transcribe(audio.getvalue())
        except Exception:
            # Network down or Sarvam unavailable: never show a crash on stage
            st.error(
                "🔌 आवाज ओळखण्याची सेवा आत्ता उपलब्ध नाही. वरचे नमुने वापरून पाहा.\n\n"
                "Voice service is unavailable right now. Please try a sample above."
            )
            st.stop()
        st.markdown(f"**You said:** {text}")
        show_result(text, autoplay_reply=True)