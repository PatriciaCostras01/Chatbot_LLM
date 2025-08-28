from __future__ import annotations
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
_api_key = os.getenv("OPENAI_API_KEY")
if not _api_key:
    raise RuntimeError("OPENAI_API_KEY lipsă în .env")
_client = OpenAI(api_key=_api_key)

def transcribe_file(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Nu găsesc fișierul audio: {path}")

    try:
        with open(path, "rb") as fp:
            resp = _client.audio.transcriptions.create(
                model="gpt-4o-mini-transcribe",
                file=fp
            )
    except Exception:
        with open(path, "rb") as fp:
            resp = _client.audio.transcriptions.create(
                model="whisper-1",
                file=fp
            )

    text = getattr(resp, "text", None)
    if not text and hasattr(resp, "data") and len(resp.data) > 0:
        text = getattr(resp.data[0], "text", None)
    if not text:
        text = str(resp)
    return text.strip()
