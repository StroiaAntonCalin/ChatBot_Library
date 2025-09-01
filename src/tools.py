import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "book_summaries.json"

def load_books():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def get_summary_by_title(title: str) -> str:
    """
    Returneaza rezumatul complet pentru un titlu exact.
    Daca nu gaseste, intoarce un mesaj prietenos.
    """
    for b in load_books():
        if b["title"].strip().lower() == title.strip().lower():
            return b["full_summary"]
    return f"Nu am gasit un rezumat pentru titlul exact: {title!r}. Verifica ortografia sau incearca alt titlu."
