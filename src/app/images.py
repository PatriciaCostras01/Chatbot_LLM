from __future__ import annotations
from openai import OpenAI
from dotenv import load_dotenv
import base64, os

load_dotenv()
_api_key = os.getenv("OPENAI_API_KEY")
if not _api_key:
    raise RuntimeError("OPENAI_API_KEY lipsă în .env")
_client = OpenAI(api_key=_api_key)

def generate_cover(title: str, themes: str = "", out_path: str = "cover.png") -> str:
    if not title:
        raise ValueError("Lipsește titlul pentru generarea imaginii.")

    prompt = (
        f"Book cover illustration for the novel '{title}'. "
        f"Focus on themes: {themes or 'friendship, freedom, adventure'}. "
        "Minimalist, modern, high-contrast, readable, avoid text."
    )

    try:
        resp = _client.images.generate(
            model="gpt-image-1",
            prompt=prompt,
            size="1024x1024"
        )
    except Exception:
        resp = _client.images.generate(
            model="gpt-4o",
            prompt=prompt,
            size="1024x1024"
        )

    b64 = resp.data[0].b64_json
    img_bytes = base64.b64decode(b64)
    with open(out_path, "wb") as f:
        f.write(img_bytes)
    return out_path
