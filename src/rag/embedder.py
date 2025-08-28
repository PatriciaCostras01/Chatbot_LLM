from typing import List
from openai import OpenAI
from src.config import get_settings

_settings = get_settings()
_client = OpenAI(api_key=_settings.openai_api_key)

EMBED_MODEL = "text-embedding-3-small"

def embed_texts(texts: List[str]) -> List[List[float]]:
    if not texts:
        return []
    resp = _client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]
