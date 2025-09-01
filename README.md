# 📚 Smart Librarian – AI cu RAG + Tool

Un chatbot care recomanda carti folosind **OpenAI GPT + RAG (ChromaDB)** si completeaza raspunsul cu un **rezumat detaliat** obtinut printr-un **tool** local `get_summary_by_title(title: str)`.

## 🔧 Cerinte acoperite
- Vector store: **ChromaDB**, initializat din `data/book_summaries.json` (10+ carti)
- Embeddings: **text-embedding-3-small** (OpenAI)
- Chatbot (CLI): **Typer + Rich**, integreaza modelul **OpenAI** si **tool calling**
- Tool: `get_summary_by_title(title: str)` care intoarce rezumatul complet
- Filtru limbaj nepotrivit (optional) – implementat
- TTS/STT/Image Gen – optional (vezi sectiunea "Extensii")

## 🗂 Structura
```
smart-librarian/
├─ data/
│  └─ book_summaries.json
├─ scripts/
│  └─ init_vector_store.py
├─ src/
│  ├─ app_cli.py
│  ├─ rag_store.py
│  ├─ tools.py
│  └─ moderation.py
├─ .env.example
├─ requirements.txt
└─ README.md
```

## 🚀 Rulare
```
cd C:\Users\<user>\Downloads\smart-librarian-starter\smart-librarian    
& "..\.venv\Scripts\python.exe" -m pip install --upgrade pip            --- for setup
& "..\.venv\Scripts\python.exe" -m pip install -r .\requirements.txt    --- for setup
"..\.venv\Scripts\python.exe" -m scripts.init_vector_store              --- initialize the vector
"..\.venv\Scripts\python.exe" -c "from src.app_cli import chat; chat()" --- start the app

cp .env.example .env
# editeaza .env si seteaza AI_API_KEY=sk-... (cheia ta)
```

### Exemple de intrebari
- `Vreau o carte despre prietenie si magie`
- `Ce recomanzi pentru cineva care iubeste povesti de razboi?`
- `Vreau o carte despre libertate si control social.`
- `Ce este 1984?`

## 🧩 Cum functioneaza (pe scurt)
1. Utilizatorul pune o intrebare.
2. RAG: cautare semantica in Chroma (top-k fragmente relevante).
3. Mesaj catre model cu instructiuni + CONTEXT (fragmentele RAG).
4. Modelul recomanda o singura carte si **apeleaza tool-ul** `get_summary_by_title` (function calling) cu titlul exact.
5. Afisam recomandarea + rezumatul complet intors de tool.

## 🛡 Cheia pentru functiile de AI
Cheia este citita din `.env` (variabila `AI_API_KEY`). Niciodata nu hardcodam chei in cod.
- Linux/Mac: `export AI_API_KEY=sk-...`
- Windows (Powershell): `$env:AI_API_KEY="sk-..."`

## 🧱 Extensii (optionale)
- **TTS**: poti adauga un modul `tts.py` si sa citesti raspunsul cu `pyttsx3` (offline) sau sa exporti un `.mp3` cu un serviciu TTS.
- **STT**: poti accepta input vocal si sa-l transcrii cu Whisper.
- **Image Gen**: dupa recomandare, poti genera o coperta sugestiva (ex: model de image generation).

## 🧪 Testare rapida
- Ruleaza `scripts/init_vector_store.py` si apoi cateva intrebari de mai sus. Verifica daca apare tool call si rezumatul complet.
- Adauga titluri noi in `data/book_summaries.json` si reinitializeaza vector store-ul.

## 📝 Note
- Seteaza `CHAT_MODEL` in `.env` la un model disponibil in contul tau (ex: `gpt-4o-mini`).
- Seteaza `EMBEDDING_MODEL` la `text-embedding-3-small` pentru cost redus.
- Daca vector store-ul nu se populeaza, verifica AI_API_KEY si conexiunea.
