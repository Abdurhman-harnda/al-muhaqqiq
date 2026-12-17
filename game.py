suspects = {
    "suspect1": {
        "name": "Fahad",
        "job": "Shop worker",
        "secret": "I have a key to the shop.",
        "Answers": [],
        "replies": {
            "where": "I was at cafe.",
            "keysaw": "I was near the shop.",
            "who": "I was with my family.",
            "what": "I don't know.",
            "key": "Oh, that key?",
        },
    },
    "suspect2": {
        "name": "Sara",
        "job": "Shop customer",
        "secret": "She witnessed the crime.",
        "Answers": [],
        "replies": {
            "where": "I was at home.",
            "keysaw": "I was near the shop.",
            "who": "I was with my friend.",
            "what": "I don't know what you are talking about.",
            "key": "What key?",
        },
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
print(f"Suspect:{suspect['name']}")

history = []
tries = 5
saw_key = False
while tries > 0:
    print(f"You have {tries} tries left.")
    tries = tries - 1
    question = input("Ask:")
    answer = ""
    question = question.lower()
    if question in history and "where" not in question:
        answer = "You already asked that question."
    elif "where" in question:
        if saw_key:
            answer = suspect["replies"]["keysaw"]
        else:
            answer = suspect["replies"]["where"]
    elif "key" in question:
        answer = suspect["replies"]["key"]
        saw_key = True
    elif "what" in question:
        answer = suspect["replies"]["what"]
    elif "who" in question:
        answer = suspect["replies"]["who"]
    elif "bye" in question:
        answer = " Goodbye."
        print(f"{suspect['name']}: {answer}")
        break
    else:
        answer = "I don't know."
    print(f"{suspect['name']}: {answer}")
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

    print("------")
print(suspect["Answers"])
