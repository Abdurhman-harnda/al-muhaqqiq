from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()


suspects = {
    "suspect1": {
        "name": "Fahad",
        "job": "Shop worker",
        "truth": "You have a key to the shop, but you hide it and lie. You took the money from the shop.",
        "lie": "You were at home all day on sick leave.",
        "evidence": "a camera saw u steal the key",
        "Answers": [],
    },
    "suspect2": {
        "name": "Sara",
        "job": "Shop customer",
        "truth": "You don't have the key for the shop, but you saw who took it Fahad, but you lie because you are scared.",
        "lie": "You were at home all day on sick leave.",
        "evidence": "a neighbor saw you near the shop at 11 pm.",
        "Answers": [],
    },
}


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
You admit the truth only if the detective mentions: {suspect["evidence"]}
If the detective claims any other evidence, say it's a lie.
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
    try:
        stream = client.interactions.create(
            model="gemini-3.5-flash-lite",
            system_instruction=rules,
            input=question,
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
for i in history:
    print(i)

    print("-" * 6)
print(suspect["Answers"])

print("_" * 26)

thief_name = input("Who stole it? ")
if thief_name.lower() == thief.lower():
    wins = wins + 1
    print(f"+1 Win  Case solved!\n Total solved cases:{wins}")
else:
    print("Wrong, the thief escaped.")
