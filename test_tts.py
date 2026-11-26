import base64
import os
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()
client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])

# The locked voice settings (from the user test)
VOICE = {
    "model": "bulbul:v4-flash",
    "speaker": "shubh_enhi_ads",
    "pace": 0.95,
    "language_code": "mr-IN",
    "speech_sample_rate": 24000,
}

reply = "जरा थांबा! पैसे मिळवण्यासाठी कधीच पिन टाकावा लागत नाही. हा मेसेज खोटा आहे, त्या लिंकवर अजिबात क्लिक करू नका."

# Stream the reply, exactly like the playground did (REST Stream, mp3)
with open("reply_stream.mp3", "wb") as f:
    for chunk in client.text_to_speech.convert_stream(
        text=reply,
        output_audio_codec="mp3",
        **VOICE,
    ):
        f.write(chunk)   # each chunk is raw audio bytes: no base64 decoding

print("Saved reply_stream.mp3")