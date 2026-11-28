import os
from dotenv import load_dotenv
from sarvamai import SarvamAI

# 1. Load SARVAM_API_KEY from the .env file into the environment
load_dotenv()

# 2. Create the client (the key is read from the environment, never hardcoded)
client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])

# 3. Send the audio file for transcription
with open("test_marathi.m4a", "rb") as audio:
    response = client.speech_to_text.transcribe(
        file=audio,
        model="saaras:v4",
        mode="transcribe",
        language_code="mr-IN",
    )

# 4. Print only what we need: never print the key
print("Transcript:", response.transcript)
print("Language:  ", response.language_code)

with open("transcript.txt", "w", encoding="utf-8") as f:
    f.write(response.transcript)