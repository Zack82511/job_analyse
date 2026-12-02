"""Ask you to classify the tasks in data.json and save your answers in test.json.

1 = completely replaceable  -> key "complete"
2 = partially replaceable   -> key "partial"
3 = non-replaceable         -> key "non_replaceable"
q = quit (your answers are already saved, you can resume later)
"""
import json
import os

RATER = "Zack"  # whose answers these are (the AI uses "AI", see test_AI.py)
CHOICES = {"1": "complete", "2": "partial", "3": "non_replaceable"}
EMPTY_STRUCTURE = {
    name: {"partial": {}, "complete": {}, "non_replaceable": {}} for name in ("Zack", "AI")
}


def load(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def save(path, content):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(content, f, ensure_ascii=False, indent=4)


data = load("data.json", None)
if data is None:
    raise SystemExit("data.json not found. Run load.py first.")

test = load("test.json", EMPTY_STRUCTURE)
my_answers = test.setdefault(RATER, {"partial": {}, "complete": {}, "non_replaceable": {}})

# Tasks already classified (so you can resume where you stopped)
already_done = {task_id for category in my_answers.values() for task_id in category}
to_do = [t for t in data["tasks"] if str(t["task_id"]) not in already_done]

print(f"{len(already_done)} already classified, {len(to_do)} remaining.")
print("1 = completely replaceable | 2 = partially replaceable | 3 = non-replaceable | q = quit\n")

for i, task in enumerate(to_do, start=1):
    print(f"[{len(already_done) + i}/{len(data['tasks'])}] {task['title']}")
    print(f"  {task['task']}")

    answer = input("Your answer (1/2/3/q): ").strip().lower()
    while answer not in CHOICES and answer != "q":
        answer = input("Enter 1, 2, 3 or q: ").strip().lower()

    if answer == "q":
        print("See you next time. Your answers are saved.")
        break

    my_answers[CHOICES[answer]][str(task["task_id"])] = task["task"]
    save("test.json", test)  # save after each answer
    print()
else:
    print(f"Done. All {len(data['tasks'])} tasks are classified.")
