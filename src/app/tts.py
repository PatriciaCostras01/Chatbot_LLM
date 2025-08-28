from __future__ import annotations
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
_api_key = os.getenv("OPENAI_API_KEY")
if not _api_key:
    raise RuntimeError("OPENAI_API_KEY lipsă în .env")
_client = OpenAI(api_key=_api_key)

def tts_to_file(text: str, out_path: str = "answer.mp3", voice: str = "verse") -> str:
    if not text or not text.strip():
        raise ValueError("Text gol pentru TTS.")

    try:
        resp = _client.audio.speech.create(
            model="gpt-4o-mini-tts", 
            voice=voice,
            input=text
        )
    except Exception:
        resp = _client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text
        )

    audio_bytes = resp.read() if hasattr(resp, "read") else resp 
    with open(out_path, "wb") as f:
        f.write(audio_bytes)
    return out_path
