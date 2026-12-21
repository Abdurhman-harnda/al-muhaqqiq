<div align="center">

# Al-Muhaqqiq · المحقق

**An Arabic and English detective game where the suspects are LLM characters that lie, panic and sometimes confess.**

[![Live demo](https://img.shields.io/badge/▶_Play-live_demo-c58e34?style=for-the-badge)](https://al-muhaqqiq.onrender.com)

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-4285F4?logo=googlegemini&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-server-1b1714)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Render](https://img.shields.io/badge/Deployed_on-Render-46E3B7?logo=render&logoColor=white)

<img src="docs/demo.gif" alt="Al-Muhaqqiq gameplay demo" width="640">

<sub>Free hosting: the first load can take about 30 seconds while the server wakes up.</sub>

</div>

---

## Contents

[The game](#the-game) · [See it in action](#see-it-in-action) · [How it works](#how-it-works) · [Retrieval evaluation](#retrieval-evaluation) · [Tech stack](#tech-stack) · [Engineering challenges](#engineering-challenges) · [Run it locally](#run-it-locally) · [API](#api) · [Project structure](#project-structure) · [Known limits](#known-limits) · [Roadmap](#roadmap)

## The game

Last night someone opened the safe in a small shop and took the cash. The street camera was broken, and nobody saw the thief's face. You have **5 questions** and **two suspects**: Fahad, the shop worker, and Sara, a regular customer. One of them is lying to you.

- **Ask freely** by voice or keyboard, in Arabic or English. There is no fixed dialogue.
- **Mention real clues** (fingerprints, the camera, the shop log) and they are pinned to the evidence board with red string.
- **Decisive evidence breaks a liar.** A weaker clue only makes a suspect give excuses.
- **Accuse once.** If you are wrong, the thief escapes.

Both suspects are LLM characters with their own memory, story, dialect and voice. They never see the evidence the player has not pointed to.

> This web version is a demo of the idea. A full 3D PC version with voice-driven interrogation is planned, possibly for Steam.

## See it in action

<table>
  <tr>
    <td align="center" width="33%"><img src="docs/confession.gif" alt="Evidence pinned, the liar confesses"><br><sub><b>Decisive evidence</b><br>The clue is pinned and Fahad confesses</sub></td>
    <td align="center" width="33%"><img src="docs/language.gif" alt="Switching between Arabic and English"><br><sub><b>Two languages</b><br>Full RTL Arabic and English in one tap</sub></td>
    <td align="center" width="33%"><img src="docs/sara.gif" alt="Questioning Sara in English"><br><sub><b>Two suspects</b><br>Sara tells a different story</sub></td>
  </tr>
</table>

## How it works

```mermaid
flowchart LR
    B["Browser<br/>vanilla JS · RTL UI · voice in"] -- "GET /ask (SSE)" --> A[FastAPI]
    A --> R["Hybrid retrieval<br/>keywords + embeddings"]
    R --> C[("case.json<br/>5 facts")]
    A -- "prompt + rules + facts" --> G["Gemini LLM<br/>Interactions API"]
    G -- "token stream" --> A
    A -- "events: id · facts · token · done" --> B
    B -- "GET /speak" --> A
    A --> T["Gemini TTS<br/>one voice per suspect"]
    M[MCP server] --> C
```

1. The player asks a question and the browser opens an **SSE** stream to `/ask`.
2. **Hybrid retrieval** finds which case facts the question points to, using keyword stems (Arabic and English) plus embedding similarity.
3. Matching facts are pinned to the board. Facts marked `proves: true` are given to the model as `[CONCLUSIVE]`.
4. The suspect's prompt separates the facts the detective pointed to from the background facts, so a suspect never reveals what the player has not found.
5. Gemini streams the reply. A client-side filter cleans the output, then the text is revealed in sync with the voice.

## Retrieval evaluation

I compared three ways of matching a player's question to the right clue. Each round is 5 questions, scored by how many were matched to the correct fact.

| Round | Keywords | Embeddings | Hybrid |
|---|---|---|---|
| 1 | 4/5 | 3/5 | **5/5** |
| 2 | 1/5 | 3/5 | **3/5** |
| 3 | 5/5 | 3/5 | **5/5** |
| 4 (untuned) | 2/5 | 3/5 | **3/5** |
| **Total** | 12/20 | 12/20 | **16/20** |

Keywords are precise but miss paraphrases. Embeddings catch paraphrases but also match unrelated clues. On round 4 the wrong extra matches were 2 for keywords, 0 for embeddings and 2 for hybrid. Hybrid is the most consistent, so the game uses it. This is a small hand-made test, not a benchmark.

**Latency on the deployed app:** about 0.74 s for retrieval, about 3.1 s to the first token and about 5.5 s from question to sound.

## Tech stack

| Area | What I used |
|---|---|
| Backend | Python, FastAPI, uvicorn |
| LLM | Gemini (`gemini-3.5-flash-lite`) through the Interactions API, with `previous_interaction_id` for conversation memory |
| Retrieval | `gemini-embedding-2` embeddings with hand-written cosine similarity, plus keyword matching |
| Streaming | Server-Sent Events (`id`, `facts`, `token`, `problem`, `done`) |
| Voice | Browser speech recognition for input. Gemini TTS for output with one voice per suspect, and browser speech as a fallback |
| MCP | An MCP server that exposes the case files as tools, tested with MCP Inspector |
| Frontend | A single HTML file with custom CSS and JS, full RTL Arabic layout, no framework |
| Deploy | Docker, Render (free plan), per-visitor rate limiting |

## Engineering challenges

- **Keeping characters in dialect.** Suspects answer in Saudi dialect. Listing banned words in the prompt made the model repeat them, so the rules are short and positive, backed by an **output filter** (`guard()`) on the client.
- **Not leaking the answer.** The prompt separates "evidence the detective pointed to" from "other true facts", and a suspect only breaks on a `[CONCLUSIVE]` fact.
- **Voice limits.** The free Gemini voice tier has a small daily quota, so the app caches audio, tracks blocked models, falls back to a backup model and then to browser speech, and shows the player which voice is active.
- **Arabic UI.** Logical CSS properties for RTL, bidi-safe text, and a language switch that re-renders the whole interface, including the evidence board.
- **Streaming with sync.** Tokens are buffered and the text is revealed at the pace of the audio, so the words and the voice stay together.

## Run it locally

```bash
git clone https://github.com/Abdurhman-harnda/al-muhaqqiq.git
cd al-muhaqqiq
pip install -r requirements.txt
```

Create a `.env` file in the project root (never commit it):

| Variable | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | yes | Gemini API key |
| `GEMINI_VOICE` | no | Set to `1` to enable the Gemini voice (limited free quota) |

Run from the project root:

```bash
python -m uvicorn app.api:app --reload
```

Open http://127.0.0.1:8000.

**Docker**

```bash
docker build -t al-muhaqqiq .
docker run --env-file .env -p 8000:8000 al-muhaqqiq
```

The key is passed at runtime and is never baked into the image.

**MCP server**

```bash
cd mcp-server
npx @modelcontextprotocol/inspector python server.py
```

## API

| Endpoint | Description |
|---|---|
| `GET /` | The game page |
| `GET /ask` | Streams a suspect's answer as SSE. Query: `question`, `suspect`, `last_id`, `lang` |
| `GET /guess` | Checks the accusation. Query: `name`. Returns `correct` and `thief` |
| `GET /speak` | Returns spoken audio for a reply (503 when the Gemini voice is disabled) |

## Project structure

```
app/
  api.py          FastAPI routes: /ask (SSE), /guess, /speak
  suspects.py     suspect profiles and prompt rules
  retrieval.py    hybrid retrieval over the case facts
  tts.py          Gemini text-to-speech with fallbacks
  case.json       the case: facts, Arabic text, keyword stems, decisive flag
  index.html      the whole frontend
  static/         videos and sound effects
docs/             demo GIFs used in this README
mcp-server/
  server.py       MCP server exposing the case files
Dockerfile
```

## Known limits

- One case with two suspects, and the thief is always the same.
- The question counter lives in the browser, and rate limits are kept in memory.
- Free hosting sleeps when idle.
- The Gemini voice is limited by the free daily quota, so it falls back to browser speech.

## Roadmap

- [ ] More cases and a random thief per game
- [ ] Hints and difficulty levels
- [ ] Automated tests and CI
- [ ] A 3D PC version

## Author

Built by **Dhoa**.
[GitHub](https://github.com/Abdurhman-harnda) · [LinkedIn](https://www.linkedin.com/in/abdulrhman-alharnda/)
