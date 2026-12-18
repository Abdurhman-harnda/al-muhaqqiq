import math
import time

from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

MODEL = "gemini-3.5-flash-lite"

suspects = {
    "suspect1": {
        "name": "Fahad",
        "job": "Shop worker",
        "truth": "You have a key to the shop, but you hide it and lie. You took the money from the shop.",
        "lie": "You were at home all day on sick leave.",
        "Answers": [],
    },
    "suspect2": {
        "name": "Sara",
        "job": "Shop customer",
        "truth": "You don't have the key for the shop, but you saw who took it Fahad, but you lie because you are scared.",
        "lie": "You were at home all day on sick leave.",
        "Answers": [],
    },
}
case_file = [
    {
        "fact": "The shop log shows the safe was opened at 11:10 pm.",
        "words": ["safe", "log", "open", "night", "11"],
    },
    {
        "fact": "The camera in the street was broken that night.",
        "words": ["camera", "video", "record"],
    },
    {"fact": "Fahad's shift ended at 9 pm.", "words": ["shift", "work", "time"]},
    {
        "fact": "A neighbor saw someone near the shop at 11 pm.",
        "words": ["neighbor", "saw", "near", "pm"],
    },
    {
        "fact": "Fahad's fingerprints were found on the safe.",
        "words": ["fingerprint", "print", "safe", "hands"],
    },
]


def embed(text):
    r = client.models.embed_content(model="gemini-embedding-2", contents=text)
    return r.embeddings[0].values


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


for item in case_file:
    item["vector"] = embed(item["fact"])


def find_facts(question):
    qv = embed(question)
    scored = [(similarity(qv, item["vector"]), item["fact"]) for item in case_file]
    scored.sort(reverse=True)
    return [fact for score, fact in scored[:1] if score > 0.6]


def find_facts_words(question):
    q = question.lower()
    found = []
    for item in case_file:
        for word in item["words"]:
            if word in q:
                found.append(item["fact"])
                break
    return found


start_chat = False
while not start_chat:
    suspect_id = input("Select a suspect (1)Fahad (2)Sara :")
    if suspect_id == "1":
        suspect = suspects["suspect1"]
        start_chat = True
    elif suspect_id == "2":
        suspect = suspects["suspect2"]
        start_chat = True
    else:
        print("Invalid ID, Select again.")

rules = f"""You are {suspect["name"]}, a {suspect["job"]}.
being questioned about a theft.
The truth: {suspect["truth"]}
Your lie: {suspect["lie"]}
Facts listed in the message are TRUE. Never call a listed fact a lie.
If the detective claims something that is not listed, say it's a lie.
You may make excuses, but if a listed fact directly proves your guilt, confess.
Never say a listed fact is wrong or a lie. Dispute what it proves instead, for example "someone was near the shop, but it wasn't me".
Answer in 1-2 short sentences, in the player's language."""


thief = "Fahad"
wins = 0

history = []
tries = 5
last_id = None
while tries > 0:
    print(f"You have {tries} tries left.")
    question = input("Ask: ")
    answer = ""

    if "bye" in question.lower():
        answer = " Goodbye."
        print(f"{suspect['name']}: {answer}")
        break
    facts = list(dict.fromkeys(find_facts_words(question) + find_facts(question)))
    extra = "\n".join(facts)
    prompt = f"TRUE facts of the case:\n{extra}\n\nDetective: {question} "
    t = time.time()
    try:
        stream = client.interactions.create(
            model=MODEL,
            system_instruction=rules,
            input=prompt,
            previous_interaction_id=last_id,
            stream=True,
        )

        print(f"{suspect['name']}: ", end="")
        new_id = last_id
        for event in stream:
            if event.event_type == "interaction.created":
                new_id = event.interaction.id
            elif event.event_type == "step.delta" and event.delta.type == "text":
                print(event.delta.text, end="", flush=True)
                answer = answer + event.delta.text
        print()
        print(f"({round(time.time() - t, 1)}s)")

        last_id = new_id
        tries = tries - 1

    except Exception as error:
        print("The Ai is busy, ask again.", error)
        continue

    history.append(question)
    suspect["Answers"].append(answer)
    if tries == 0:
        print(f"{suspect['name']} gets angry, You have no more tries left. Game Over.")

print("Case Report:")
print("---------------------")
print(f"Suspect:{suspect['name']}")
print(f"Job: {suspect['job']}")
print("number of questions asked:", " ", len(history))

print("_" * 50)

for q, a in zip(history, suspect["Answers"]):
    print("You:", q)
    print(suspect["name"] + ":", a)

print("_" * 50)

thief_name = input("Who stole it? ")
if thief_name.lower() == thief.lower():
    wins = wins + 1
    print(f"+1 Win  Case solved!\n Total solved cases:{wins}")
else:
    print("Wrong, the thief escaped.")
