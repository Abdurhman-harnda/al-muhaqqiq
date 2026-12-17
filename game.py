suspects = {
    "suspect1": {
        "name": "Fhad",
        "job": "Shop worker",
        "secret": "I have a key to the shop.",
        "Answers": [],
    },
    "suspect2": {
        "name": "Sara",
        "job": "Shop customer",
        "secret": "She witnest",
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
        answer = " You already asked that question."
    elif "where" in question:
        if saw_key:
            answer = " OK... I was near the shop."
        else:
            answer = " I was at home."
    elif "key" in question:
        answer = " What key?"
        saw_key = True
    elif "what" in question:
        answer = " i don't know what you are talking about."
    elif "who" in question:
        answer = " I was with my friend."
    elif "bye" in question:
        answer = " Goodbye."
        break
    else:
        answer = " I don't know."
    print(f"{suspect['name']}:{answer}")
    history.append(question)
    suspect["Answers"].append(answer)
    if tries == 0:
        print(f"{suspect['name']} get angry, You have no more tries left. Game Over.")

print("Case Report:")
print("---------------------")
print(f"Suspect:{suspect['name']}")
print(f"Job: {suspect['job']}")
print("number of questions asked:", " ", len(history))
for i in history:
    print(i)

    print("------")
print(suspect["Answers"])
