import json
import math
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

CASE_PATH = Path(__file__).parent / "case.json"


def load():
    with open(CASE_PATH, encoding="utf-8") as f:
        return json.load(f)


def embed(text):
    r = client.models.embed_content(model="gemini-embedding-2", contents=text)
    return r.embeddings[0].values


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


case_file = load()
vectors = [embed(item["fact"]) for item in case_file]
PROOF = {item["fact"]: item.get("proves", False) for item in case_file}
AR = {item["fact"]: item.get("ar", item["fact"]) for item in case_file}


def find_facts(question):
    qv = embed(question)
    scored = [(similarity(qv, v), item["fact"]) for v, item in zip(vectors, case_file)]
    scored.sort(reverse=True)
    return [f for score, f in scored[:1] if score > 0.6]


def find_facts_words(question):
    q = question.lower()
    result = []
    for item in case_file:
        for w in item["words"]:
            if w in q:
                result.append(item["fact"])
                break
    return result


def find_all(question):
    """Hybrid: keywords + embeddings, no duplicates."""
    return list(dict.fromkeys(find_facts_words(question) + find_facts(question)))
