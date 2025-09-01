import os
from pathlib import Path
from typing import List, Dict, Any

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
import json

load_dotenv()

CHROMA_DB_DIR = os.getenv("CHROMA_DB_DIR", ".chroma")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
AI_API_KEY = os.getenv("AI_API_KEY")

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "book_summaries.json"

def get_client_and_collection(collection_name: str = "books"):
    """
    Initializeaza un client Chroma si colectia necesara.
    """
    client = chromadb.PersistentClient(
        path=CHROMA_DB_DIR,
        settings=Settings(allow_reset=True)
    )

    if AI_API_KEY is None:
        raise RuntimeError("Nu ai setat AI_API_KEY in .env. Vezi .env.example")

    openai_ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=AI_API_KEY,
        model_name=EMBEDDING_MODEL
    )

    col = client.get_or_create_collection(
        name=collection_name,
        embedding_function=openai_ef,
        metadata={"hnsw:space": "cosine"},
    )
    return client, col

def load_books() -> List[Dict[str, Any]]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def reset_and_populate(collection_name: str = "books"):
    client, col = get_client_and_collection(collection_name)
    # reset doar colectia curenta (nu tot DB-ul)
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
    _, col = get_client_and_collection(collection_name)

    docs = load_books()
    ids, texts, metas = [], [], []
    for i, b in enumerate(docs, start=1):
        ids.append(f"book-{i}")
        # textul folosit la embeddings: titlu + temele + rezumat scurt
        text = f"Title: {b['title']}\nThemes: {', '.join(b['themes'])}\nSummary: {b['short_summary']}"
        texts.append(text)
        metas.append({"title": b["title"], "themes": ", ".join(b["themes"])})

    col.add(ids=ids, documents=texts, metadatas=metas)
    return len(ids)

def semantic_search(query: str, n_results: int = 4, collection_name: str = "books"):
    _, col = get_client_and_collection(collection_name)
    res = col.query(query_texts=[query], n_results=n_results)
    # Restructure the result
    out = []
    for i in range(len(res["ids"][0])):
        out.append({
            "id": res["ids"][0][i],
            "document": res["documents"][0][i],
            "distance": res.get("distances", [[None]])[0][i],
            "metadata": res.get("metadatas", [[{}]])[0][i],
        })
    return out
