import json

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse

from retrieval import client, find_all

MODEL = "gemini-3.5-flash-lite"

app = FastAPI()

suspects = {
    "fahad": {
        "name": "Fahad",
        "job": "Shop worker",
        "truth": "You have a key to the shop, but you hide it and lie. You took the money from the shop.",
        "lie": "You were at home all day on sick leave.",
    },
    "sara": {
        "name": "Sara",
        "job": "Shop customer",
        "truth": "You don't have the key for the shop, but you saw who took it Fahad, but you lie because you are scared.",
        "lie": "You were at home all day on sick leave.",
    },
}


def make_rules(s):
    return f"""You are {s["name"]}, a {s["job"]}.
being questioned about a theft.
The truth: {s["truth"]}
Your lie: {s["lie"]}
Facts listed in the message are TRUE. Never call a listed fact a lie.
If the detective claims something that is not listed, say it's a lie.
You may make excuses, but if a listed fact directly proves your guilt, confess.
Never say a listed fact is wrong or a lie. Dispute what it proves instead, for example "someone was near the shop, but it wasn't me".
Mention your alibi only when asked where you were or what you did. Do not repeat it in every answer.
Answer exactly what was asked, and use the facts only if they are relevant to the question.
Answer in 1-2 short sentences, in the player's language."""


def sse(event, data):
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/ask")
def ask(question: str, suspect: str = "fahad", last_id: str = ""):
    if suspect not in suspects:
        raise HTTPException(status_code=404, detail="Unknown suspect")
    s = suspects[suspect]
    facts = "\n".join(find_all(question))
    prompt = f"TRUE facts of the case:\n{facts}\n\nDetective: {question}"

    def stream():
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


thief = "fahad"


@app.get("/guess")
def guess(name: str):
    return {"correct": name.lower() == thief}
