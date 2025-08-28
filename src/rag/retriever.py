# src/rag/retriever.py
from typing import List, Dict
import chromadb
from src.rag.embedder import embed_texts

PERSIST_DIR = ".chroma"
COLLECTION = "books"

def search_books(query: str, k: int = 3) -> List[Dict]:
    if not query or not query.strip():
        return []

    client = chromadb.PersistentClient(path=PERSIST_DIR)
    coll = client.get_or_create_collection(name=COLLECTION)

    q_vec = embed_texts([query])[0]

    res = coll.query(
        query_embeddings=[q_vec],
        n_results=max(1, k),
        include=["documents", "metadatas", "distances"]
    )

    if not res or not res.get("documents"):
        return []

    docs = res["documents"][0] or []
    metas = res["metadatas"][0] or []
    dists = res.get("distances", [[]])[0] or [None] * len(docs)

    results = []
    for doc, meta, dist in zip(docs, metas, dists):
        title = (meta or {}).get("title", "Unknown")
        snippet = doc
        if "Summary:" in doc:
            snippet = doc.split("Summary:", 1)[1].strip()
        sim = None
        if dist is not None:
            try:
                sim = 1.0 - float(dist) 
            except Exception:
                sim = None

        results.append({
            "title": title,
            "snippet": snippet,
            "distance": dist,
            "similarity": sim
        })

    return results

if __name__ == "__main__":
    import sys, json
    q = " ".join(sys.argv[1:]) or "Vreau o carte despre prietenie si magie"
    out = search_books(q, k=3)
    print(json.dumps(out, ensure_ascii=False, indent=2))
