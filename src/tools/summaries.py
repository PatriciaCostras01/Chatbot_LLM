from __future__ import annotations
from pathlib import Path
from typing import Dict, List
import json
import unicodedata

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "book_summaries.json"

def _strip_accents(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))

def _norm(s: str) -> str:
    return _strip_accents(s or "").strip().lower()

def _load_summaries() -> Dict[str, str]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Nu găsesc fișierul: {DATA_PATH}")
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    out: Dict[str, str] = {}
    for row in data:
        title = (row.get("title") or "").strip()
        summary = (row.get("summary") or "").strip()
        if title and summary:
            out[_norm(title)] = summary
    if not out:
        raise ValueError("book_summaries.json nu conține intrări valide (title + summary).")
    return out

def get_summary_by_title(title: str) -> str:
    lookup = _load_summaries()
    key = _norm(title)
    return lookup.get(key, "Nu am găsit rezumatul pentru acest titlu exact. Verifică ortografia.")

def list_titles() -> List[str]:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return [row["title"] for row in data if row.get("title")]

if __name__ == "__main__":
    import sys
    query_title = " ".join(sys.argv[1:]) or "1984"
    print(get_summary_by_title(query_title))
