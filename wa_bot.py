"""Jara Thamba on WhatsApp (spike).

Polls WaAPI every few seconds. When someone sends a voice note (or a text),
it runs the SAME pipeline as the app: Sarvam speech-to-text -> checker ->
approved reply, and sends the reply back on WhatsApp.
Run:  python wa_bot.py      Stop: Ctrl+C
"""
import base64
import os
import time
from pathlib import Path

from sarvamai import SarvamAI

import checker
from content import get_reply
from waapi import call, load_env

POLL_SECONDS = 3
BADGE = {"SCAM": "🛑 Scam pattern found", "SUSPICIOUS": "⚠️ Be careful",
         "LIKELY_SAFE": "✅ No scam signs found", "RETRY": "🔁 Please say it again"}
HELPLINE = "If money has already gone: call 1930 or report at cybercrime.gov.in"


def transcribe(audio: bytes) -> str:
    client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"].strip())
    response = client.speech_to_text.transcribe(
        file=("voice.ogg", audio, "audio/ogg"),
        model="saaras:v4", mode="transcribe", language_code="mr-IN")
    return response.transcript


def reply_text(result, language: str) -> str:
    """get_reply's return shape isn't known here, so accept str, dict or tuple."""
    reply = get_reply(result.category, language)
    if isinstance(reply, dict):
        reply = reply.get("text") or next(
            (v for v in reply.values() if isinstance(v, str)), "")
    elif isinstance(reply, (tuple, list)):
        reply = next((v for v in reply if isinstance(v, str)), "")
    return str(reply)


def reply_audio_path(result, language: str):
    """Find the approved reply clip inside whatever get_reply returns."""
    reply = get_reply(result.category, language)
    items = reply.values() if isinstance(reply, dict) else (
        reply if isinstance(reply, (tuple, list)) else [reply])
    for item in items:
        path = Path(str(item))
        if path.suffix.lower() in (".wav", ".mp3", ".ogg", ".m4a") and path.exists():
            return path
    return None


def send_voice(chat_id: str, path: Path):
    """Send the same pre-recorded reply the app plays, as a WhatsApp voice note."""
    call("send-media", {"chatId": chat_id,
                        "mediaBase64": base64.b64encode(path.read_bytes()).decode(),
                        "mediaName": path.name, "asVoice": False})


def handle(chat_id: str, kind: str):
    """kind is 'ptt' (voice note) or 'chat' (text)."""
    resp = call("fetch-messages", {"chatId": chat_id, "limit": 1, "includeMedia": kind == "ptt"})
    item = resp["data"]["data"][0]
    raw = item["message"]["_data"]
    if kind == "ptt":
        text = transcribe(base64.b64decode(item["media"]["data"]))
    else:
        text = raw.get("body", "")
    result = checker.classify(text)
    detect = getattr(checker, "detect_language", None)
    language = detect(text) if detect else "marathi"
    lines = [f"*{BADGE.get(result.verdict, result.verdict)}*",
             f"_You said:_ {text}", "", reply_text(result, language)]
    if result.verdict == "SCAM":
        lines += ["", HELPLINE]
    call("send-message", {"chatId": chat_id, "message": "\n".join(lines)})
    audio = reply_audio_path(result, language)
    if audio:
        send_voice(chat_id, audio)
    else:
        print("   (no reply clip found for", result.category, language, ")")
    print(f"[{time.strftime('%H:%M:%S')}] {kind} -> {result.verdict} {result.category} | {text}")


def latest_incoming():
    """Yield (message_id, chat_id, type) for each chat's latest incoming message."""
    chats = call("get-chats", {"limit": 5})["data"]["data"]
    for chat in chats:
        last = (chat.get("lastMessage") or {}).get("_data") or {}
        msg_id = (last.get("id") or {}).get("_serialized")
        if msg_id and not last["id"].get("fromMe") and not chat.get("isGroup"):
            yield msg_id, chat["id"]["_serialized"], last.get("type")


if __name__ == "__main__":
    load_env()
    seen = {msg_id for msg_id, _, _ in latest_incoming()}  # ignore old messages
    print("Jara Thamba WhatsApp bot running. Send a voice note. Ctrl+C to stop.")
    while True:
        try:
            for msg_id, chat_id, kind in latest_incoming():
                if msg_id in seen:
                    continue
                seen.add(msg_id)
                if kind in ("ptt", "chat"):
                    handle(chat_id, kind)
        except KeyboardInterrupt:
            raise
        except Exception as e:  # keep running on stage, show the reason
            print("error:", type(e).__name__, e)
        time.sleep(POLL_SECONDS)