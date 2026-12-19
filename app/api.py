import json
import os
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.retrieval import AR, PROOF, client, find_all, find_facts_words
from app.suspects import make_rules, suspects, thief
from app.tts import speech

MODEL = "gemini-3.5-flash-lite"
HERE = Path(__file__).parent

PER_VISITOR = 20  # questions per visitor per hour
DAILY_TOTAL = 300  # questions for everyone per day
hits = defaultdict(list)
today = {"date": date.today(), "count": 0}

app = FastAPI()
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")


def allowed(request):
    ip = (
        request.headers.get("x-forwarded-for", request.client.host)
        .split(",")[0]
        .strip()
    )
    now = time.time()
    if today["date"] != date.today():
        today["date"] = date.today()
        today["count"] = 0
    hits[ip] = [t for t in hits[ip] if now - t < 3600]
    if len(hits[ip]) >= PER_VISITOR or today["count"] >= DAILY_TOTAL:
        return False
    hits[ip].append(now)
    today["count"] += 1
    return True


def sse(event, data):
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@app.get("/")
def home():
    return FileResponse(HERE / "index.html")


@app.get("/ask")
def ask(
    request: Request,
    question: str,
    suspect: str = "fahad",
    last_id: str = "",
    lang: str = "en",
):
    if suspect not in suspects:
        raise HTTPException(status_code=404, detail="Unknown suspect")

    if not allowed(request):

        def blocked():
            yield sse("problem", "Too many questions today, try again later.")
            yield sse("done", "")

        return StreamingResponse(blocked(), media_type="text/event-stream")

    question = question[:300]
    s = suspects[suspect]
    cited_words = set(find_facts_words(question))
    all_found = find_all(question)
    found = [
        {"text": f, "ar": AR.get(f, f), "conclusive": PROOF.get(f, False)}
        for f in all_found
    ]
    cited = (
        "\n".join(
            ("[CONCLUSIVE] " if PROOF.get(f) else "") + f
            for f in all_found
            if f in cited_words
        )
        or "(none)"
    )
    background = "\n".join(f for f in all_found if f not in cited_words) or "(none)"
    language = (
        "Arabic, Saudi dialect"
        if lang == "ar"
        else "English only. Do not use any Arabic."
    )
    prompt = (
        f"Reply language: {language}\n\n"
        f"Evidence the detective pointed to just now (react to it):\n{cited}\n\n"
        f"Other true facts (background only; you do not know the police found them. "
        f"Never mention them unless the detective asks about them directly):\n{background}\n\n"
        f"Detective: {question}"
    )

    def stream():
        yield sse("facts", found)
        try:
            events = client.interactions.create(
                model=MODEL,
                system_instruction=make_rules(s),
                input=prompt,
                previous_interaction_id=last_id or None,
                stream=True,
            )
            for event in events:
                if event.event_type == "interaction.created":
                    yield sse("id", event.interaction.id)
                elif event.event_type == "step.delta" and event.delta.type == "text":
                    yield sse("token", event.delta.text)
        except Exception as error:
            print(error)
            yield sse("problem", "The AI is busy, ask again.")
        yield sse("done", "")

    return StreamingResponse(stream(), media_type="text/event-stream")


@app.get("/speak")
def speak(text: str, suspect: str = "fahad"):
    if os.getenv("GEMINI_VOICE") != "1":
        raise HTTPException(status_code=503, detail="Gemini voice is off")
    if suspect not in suspects:
        raise HTTPException(status_code=404, detail="Unknown suspect")
    try:
        wav = speech(text[:300], suspects[suspect]["voice"])
    except Exception as error:
        print(error)
        raise HTTPException(status_code=503, detail="Voice unavailable")
    return Response(content=wav, media_type="audio/wav")


@app.get("/guess")
def guess(name: str):
    return {"correct": name.lower() == thief, "thief": thief}
