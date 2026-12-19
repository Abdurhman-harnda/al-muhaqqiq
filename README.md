# Al-Muhaqqiq | المحقق
Interrogate AI suspects in a detective game. Each suspect lies, makes excuses,
and confesses only when you present real evidence from the case file.

Status: learning project. Text version works; web version (FastAPI) is next.

## How it works
- **LLM** (Gemini): plays the suspect, driven by a per-suspect "truth" and "lie".
- **RAG**: each question retrieves matching facts from `case.json`, so the
  suspect only treats real evidence as true and calls invented evidence a lie.
- **Streaming (SSE)**: answers appear word by word.
- **MCP server** (`mcp_server/`): tools to add, list and search clues.

## Run
    pip install google-genai python-dotenv "mcp[cli]"
    # put GEMINI_API_KEY=... in a .env file
    python game.py

## Retrieval evaluation
Facts are retrieved by keywords, embeddings, or both (hybrid, used in the game).

| Round | Questions | Keywords | Embeddings | Hybrid |
|---|---|---|---|---|
| 1 | first 5, keywords hand-picked | 4/5 | 3/5 | 5/5 |
| 2 | same, keywords auto-generated | 1/5 | 3/5 | 3/5 |
| 3 | same, keywords stored per fact | 5/5 | 3/5 | 5/5 |
| 4 | 5 new questions, not tuned for | 2/5 | 3/5 | 3/5 |

Findings:
- Keywords score well only on questions I anticipated (5/5 tuned, 2/5 new).
- Embeddings were stable across rounds and added no wrong facts in round 4.
- A question with no matching fact correctly returned nothing in all methods.
- Small test (5 questions, 5 facts). Next: a larger test set.

## Model test
gemini-3.6-flash took about 245s per answer; gemini-3.5-flash-lite about 6s.
The game uses flash-lite.

python -m uvicorn app.api:app --reload