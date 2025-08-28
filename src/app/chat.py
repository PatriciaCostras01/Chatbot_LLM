from __future__ import annotations
from typing import List, Dict
from openai import OpenAI
from dotenv import load_dotenv
import os, json

from src.rag.retriever import search_books
from src.tools.summaries import get_summary_by_title

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OPENAI_API_KEY lipsă în .env")
client = OpenAI(api_key=api_key)

MODEL = "gpt-4o-mini"

TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_summary_by_title",
        "description": "Returnează rezumatul complet pentru un titlu exact.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Titlul exact al cărții"}
            },
            "required": ["title"]
        }
    }
}]

def _format_candidates(cands: List[Dict]) -> str:
    lines = []
    for i, c in enumerate(cands, start=1):
        snippet = (c.get("snippet") or "").split(".")[0][:200].strip()
        title = c.get("title", "Unknown")
        lines.append(f"{i}. {title} — {snippet}...")
    return "\n".join(lines)

def chat_once(user_query: str, k: int = 3) -> str:
    candidates = search_books(user_query, k=k)
    if not candidates:
        return (
            "Nu am găsit potriviri pe baza întrebării tale.\n"
            "Încearcă să menționezi teme/chei precum: 'prietenie', 'magie', 'război', "
            "'libertate', 'control social', 'aventură', 'fantasy', etc."
        )

    candidate_block = _format_candidates(candidates)

    system = (
        "Ești Smart Librarian. Primești o listă de cărți candidate rezultate din RAG. "
        "Reguli:\n"
        "1) Alege EXACT UN titlu din listă (titlul exact cum apare) care potrivește cel mai bine întrebarea.\n"
        "2) Apelează function-calling-ul `get_summary_by_title` cu titlul exact ales.\n"
        "3) Răspunde în română, concis și prietenos, cu structura:\n"
        "   - Recomandare: <Titlul>\n"
        "   - De ce: <2-3 fraze ancorate în temele cerute>\n"
        "   - Rezumat complet: <rezultatul tool-ului>\n"
        "4) Dacă mai multe cărți par bune, alege-o pe cea mai bine aliniată tematic.\n"
        "5) Nu inventa titluri care nu sunt în lista dată.\n"
        "6) IMPORTANT: Apelează tool-ul O SINGURĂ DATĂ."
    )

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_query},
        {
            "role": "assistant",
            "content": "Cărți candidate (top în ordinea relevanței):\n" + candidate_block
        },
    ]

    first = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
    )
    msg = first.choices[0].message

    if getattr(msg, "tool_calls", None):
        tool_msgs = []
        chosen_title = None

        for tc in msg.tool_calls:
            if tc.function.name != "get_summary_by_title":
                continue

            try:
                args = json.loads(tc.function.arguments or "{}")
            except Exception:
                args = {}
            title = args.get("title") or candidates[0]["title"]
            chosen_title = title

            full_summary = get_summary_by_title(title)
            tool_msgs.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": full_summary
            })

        messages.append(msg)
        messages.extend(tool_msgs)

        final = client.chat.completions.create(
            model=MODEL,
            messages=messages
        )
        return final.choices[0].message.content

    chosen_title = candidates[0]["title"]
    tool_result = get_summary_by_title(chosen_title)
    return (
        f"Recomandare: {chosen_title}\n"
        f"De ce: se potrivește cel mai bine temelor menționate în întrebare.\n"
        f"Rezumat complet: {tool_result}"
    )

if __name__ == "__main__":
    q = "Vreau o carte despre prietenie și magie"
    print(chat_once(q))
