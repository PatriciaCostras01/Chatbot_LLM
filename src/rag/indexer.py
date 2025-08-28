from pathlib import Path
import json
import uuid
import chromadb
from typing import List, Tuple
from src.rag.embedder import embed_texts

PERSIST_DIR = ".chroma"
COLLECTION = "books"

def _load_books(json_path: str) -> List[Tuple[str, str]]:
    data = json.loads(Path(json_path).read_text(encoding="utf-8"))
    items = []
    for row in data:
        title = (row.get("title") or "").strip()
        summary = (row.get("summary") or "").strip()
        if title and summary:
            items.append((title, summary))
    if not items:
        raise ValueError("JSON-ul nu conține elemente valide (title+summary).")
    return items

def build_index(json_path: str = "src/data/book_summaries.json") -> None:
    books = _load_books(json_path)
    docs = [f"Title: {t}\nSummary: {s}" for t, s in books]
    metadatas = [{"title": t} for t, _ in books]
    ids = [str(uuid.uuid4()) for _ in books]

    vectors = embed_texts(docs)

    client = chromadb.PersistentClient(path=PERSIST_DIR)
    coll = client.get_or_create_collection(name=COLLECTION, metadata={"hnsw:space": "cosine"})

    coll.upsert(ids=ids, documents=docs, metadatas=metadatas, embeddings=vectors)

    print(f"[INDEX] Am indexat {len(docs)} cărți în colecția '{COLLECTION}' la {PERSIST_DIR}.")

if __name__ == "__main__":
    build_index()
