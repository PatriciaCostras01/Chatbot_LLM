# src/app/filters.py
from __future__ import annotations
import re

_OFFENSIVE_PATTERNS = [
    r"\b(zdreanță|prost|idiot|handicapat|dobitoc|muie|pula|cur|dracu|futu-ți)\b",
]

_COMPILED = [re.compile(pat, flags=re.IGNORECASE) for pat in _OFFENSIVE_PATTERNS]

def contains_profanity(text: str) -> bool:
    if not text:
        return False
    return any(p.search(text) for p in _COMPILED)

def safe_reply() -> str:
    return (
        "Prefer să păstrăm conversația într-un limbaj civilizat 🙂.\n"
        "Poți reformula întrebarea, iar eu te ajut cu drag!"
    )
