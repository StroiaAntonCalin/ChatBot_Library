import os
import json
from typing import List, Dict, Any, Optional

import typer
from rich.console import Console
from rich.markdown import Markdown
from dotenv import load_dotenv
from unidecode import unidecode

from openai import OpenAI

from .rag_store import semantic_search
from .tools import get_summary_by_title, load_books
from .moderation import check_message

app = typer.Typer(add_completion=False)
console = Console()

def as_context(snippets: List[Dict[str, Any]]) -> str:
    """Formateaza rezultatele RAG intr-un context lizibil pentru prompt."""
    lines = []
    for i, s in enumerate(snippets, start=1):
        title = s["metadata"]["title"]
        lines.append(f"[{i}] Title: {title}\n{s['document']}\n")
    return "\n".join(lines)

def tool_schema() -> List[Dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": "get_summary_by_title",
                "description": "Returneaza rezumatul complet pentru un titlu exact de carte.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Titlul EXACT al cartii pentru care vrei rezumatul complet."
                        }
                    },
                    "required": ["title"]
                }
            }
        }
    ]

@app.command()
def chat():
    """
    Chatbot CLI: recomandari de carti pe baza temelor (RAG) + tool de rezumat.
    """
    load_dotenv()
    api_key = os.getenv("AI_API_KEY")
    chat_model = os.getenv("CHAT_MODEL", "gpt-4o-mini")
    if not api_key:
        typer.secho("Eroare: lipseste AI_API_KEY in .env", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    client = OpenAI(api_key=api_key)

    console.print(Markdown("# 📚 Smart Librarian\nScrie ce te intereseaza (ex: 'Vreau o carte despre prietenie si magie').\nTasteaza 'exit' pentru a iesi.\n"))

    history: List[Dict[str, str]] = [
        {"role": "system", "content": "Esti un bibliotecar AI prietenos. Recomanda o singura carte potrivita. Dupa recomandare, apeleaza tool-ul pentru a afisa rezumatul complet."}
    ]

    while True:
        user_msg = typer.prompt("> ")

        if user_msg.strip().lower() in {"exit", "quit"}:
            break

        # Filtru limbaj nepotrivit (optional)
        bad = check_message(user_msg)
        if bad:
            console.print(f"[yellow]{bad}[/yellow]")
            continue

        # RAG: cautare semantica in vector store
        snippets = semantic_search(user_msg, n_results=4)
        context_block = as_context(snippets)

        # Construim mesajul catre model
        rag_instruction = (
            "Foloseste CONTEXTUL de mai jos (rezultate RAG din rezumate scurte). "
            "Recomanda **o singura carte**, format:\n"
            "Recomandare: <Titlu Cartea>\n"
            "De ce: <2-4 propozitii scurte>\n"
            "Dupa recomandare, daca titlul este identificat, apeleaza tool-ul `get_summary_by_title` cu titlul EXACT pentru a afisa rezumatul complet."
        )
        history.extend([
            {"role": "system", "content": rag_instruction + "\n\nCONTEXT:\n" + context_block},
            {"role": "user", "content": user_msg}
        ])

        # Prima runda: ii dam voie sa aleaga si sa ceara tool call
        first = client.chat.completions.create(
            model=chat_model,
            messages=history,
            tools=tool_schema(),
            tool_choice="auto",
            temperature=0.4,
        )

        choice = first.choices[0]
        msg = choice.message

        if msg.tool_calls:
            # Proceseaza tool calls
            for tc in msg.tool_calls:
                if tc.function.name == "get_summary_by_title":
                    args = json.loads(tc.function.arguments or "{}")
                    title = args.get("title")
                    summary = get_summary_by_title(title or "")
                    history.append({
                        "role": "assistant",
                        "tool_calls": [t.model_dump() for t in msg.tool_calls]  # preserve tool_calls
                    })
                    history.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "name": "get_summary_by_title",
                        "content": summary
                    })

            # A doua runda: lasa modelul sa compuna raspunsul final cu rezumatul complet
            second = client.chat.completions.create(
                model=chat_model,
                messages=history,
                temperature=0.3
            )
            final_text = second.choices[0].message.content or ""
        else:
            # Daca nu a chemat tool-ul, afisam raspunsul direct
            final_text = msg.content or ""

        console.print(Markdown(final_text))
        # scurteaza istoricul ca sa nu creasca la infinit
        history = history[-12:]

if __name__ == "__main__":
    app()
