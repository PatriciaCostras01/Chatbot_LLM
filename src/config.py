# src/config.py
from dataclasses import dataclass
from dotenv import load_dotenv
import os

load_dotenv()

@dataclass
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")

def get_settings() -> Settings:
    s = Settings()
    if not s.openai_api_key:
        raise RuntimeError(
            "OPENAI_API_KEY lipsă. Creează un fișier .env pe baza .env.example."
        )
    return s
