from __future__ import annotations
import sys, argparse, re
from typing import Optional

from src.app.chat import chat_once
from src.app.filters import contains_profanity, safe_reply
from src.app.tts import tts_to_file
from src.app.stt import transcribe_file
from src.app.images import generate_cover

WELCOME = """\
Smart Librarian 📚
Scrie o întrebare despre ce fel de carte cauți.
Comenzi interactive:  exit | quit | q
"""

_TITLE_RE = re.compile(r"^\s*[-•]?\s*Recomandare:\s*(.+?)\s*$",
                       flags=re.IGNORECASE | re.MULTILINE)

def parse_args(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Smart Librarian CLI")
    ap.add_argument("query", nargs="*", help="Întrebarea ta (dacă lipsește, intră în mod interactiv)")
    ap.add_argument("--safe", action="store_true", help="Activează filtrul de limbaj nepotrivit")
    ap.add_argument("--tts-out", type=str, default=None, help="Scrie răspunsul și în fișier MP3 (ex: out.mp3)")
    ap.add_argument("--voice-in", type=str, default=None, help="Transcrie din fișier audio și folosește ca întrebare")
    ap.add_argument("--image-out", type=str, default=None, help="Generează o copertă pentru cartea recomandată (ex: cover.png)")
    ap.add_argument("--voice", type=str, default="verse", help="Vocea TTS (ex: verse)")
    return ap.parse_args(argv)

def maybe_tts(ans: str, out_path: Optional[str], voice: str) -> None:
    if out_path:
        try:
            tts_to_file(ans, out_path=out_path, voice=voice)
            print(f"[TTS] Audio salvat la: {out_path}")
        except Exception as e:
            print(f"[TTS] Eroare: {e}")

def extract_title(ans: str) -> Optional[str]:
    m = _TITLE_RE.search(ans or "")
    if m:
        return m.group(1).strip(" .-–—")
    m2 = re.search(r"Recomandare:\s*(.+)", ans or "", flags=re.IGNORECASE)
    if m2:
        return m2.group(1).splitlines()[0].strip(" .-–—")
    return None


def maybe_image(ans: str, out_path: Optional[str], themes_hint: str = "") -> None:
    if not out_path:
        return
    title = extract_title(ans)
    if not title:
        print("[IMG] Nu am putut detecta titlul din răspuns. Asigură-te că formatul conține 'Recomandare: <Titlu>'.")
        return
    try:
        pth = generate_cover(title, themes=themes_hint, out_path=out_path)
        print(f"[IMG] Imagine salvată la: {pth}")
    except Exception as e:
        print(f"[IMG] Eroare generare imagine: {e}")

def run_single(query: str, args: argparse.Namespace) -> None:
    if args.safe and contains_profanity(query):
        print("Bot:\n" + safe_reply())
        return
    ans = chat_once(query)
    print("Bot:\n" + ans)
    maybe_tts(ans, args.tts_out, args.voice)
    maybe_image(ans, args.image_out, themes_hint=query)

def interactive_loop(args: argparse.Namespace) -> None:
    print(WELCOME)
    while True:
        try:
            line = input("Tu: ").strip()
            if line.lower() in {"exit", "quit", "q"}:
                print("La revedere! 👋")
                break

            if line.startswith("/transcribe "):
                audio_path = line.replace("/transcribe", "", 1).strip()
                if not audio_path:
                    print("[STT] Folosește: /transcribe path_către_audio.wav")
                    continue
                try:
                    line = transcribe_file(audio_path)
                    print(f"[STT] Transcris: {line}")
                except Exception as e:
                    print(f"[STT] Eroare: {e}")
                    continue

            if args.safe and contains_profanity(line):
                print("Bot:\n" + safe_reply())
                continue

            ans = chat_once(line)
            print("\n──────── Răspuns ────────")
            print(ans)
            print("─────────────────────────\n")
            maybe_tts(ans, args.tts_out, args.voice)
            maybe_image(ans, args.image_out, themes_hint=line)

        except KeyboardInterrupt:
            print("\nLa revedere! 👋")
            break
        except Exception as e:
            print(f"\n[EROARE] {e}\n")
            continue

def main() -> None:
    args = parse_args(sys.argv[1:])

    base_query = None
    if args.voice_in:
        try:
            base_query = transcribe_file(args.voice_in)
            print(f"[STT] Întrebare transcrisă: {base_query}")
        except Exception as e:
            print(f"[STT] Eroare transcriere: {e}")
            sys.exit(1)

    if args.query or base_query:
        q = " ".join(args.query).strip() if args.query else base_query
        if not q:
            print("Te rog oferă o întrebare.")
            return
        print(f"Tu: {q}\n")
        run_single(q, args)
        return

    interactive_loop(args)

if __name__ == "__main__":
    main()
