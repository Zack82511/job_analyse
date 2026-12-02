"""
Automatically classify the tasks in data.json with Claude.
Results are saved in test.json, under the "AI" key.
You can stop (Ctrl+C) and resume later.
"""
import anthropic
import json
import os

RATER = "AI"
MODEL = "claude-sonnet-5-5"

# One tool per category: Claude "picks" the category by calling the tool.
AI_tools = [
    {
        "name": "complete",
        "description": "Classify the task as completely replaceable by AI.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "partial",
        "description": "Classify the task as partially replaceable by AI.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "non_replaceable",
        "description": "Classify the task as non-replaceable by AI.",
        "input_schema": {"type": "object", "properties": {}},
    },
]

system_prompt = (
    "You are an automatic task classifier, as part of a study that measures how "
    "replaceable by AI the tasks of certain jobs are. "
    "The three categories are: completely replaceable, partially replaceable "
    "and non-replaceable. Use two criteria: the level of risk if the task is "
    "done badly, and the ability of AI to do the task with today's technology. "
    "You must always call exactly one of the three tools. Never write any text."
)

client = anthropic.Anthropic()


def classify(task, attempts=3):
    """Send a task to Claude and return the chosen category (or None)."""
    text = f"Job title: {task['title']}\nTask: {task['task']}"

    for _ in range(attempts):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1000,
            system=system_prompt,
            messages=[{"role": "user", "content": text}],
            tools=AI_tools,
        )

        for block in response.content:
            if block.type == "tool_use":
                return block.name  # tool name == category key in test.json

    return None  # Claude never called a tool


def load(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def save(path, content):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(content, f, ensure_ascii=False, indent=4)


EMPTY_STRUCTURE = {
    name: {"partial": {}, "complete": {}, "non_replaceable": {}} for name in ("Zack", "AI")
}

data = load("data.json", None)
if data is None:
    raise SystemExit("data.json not found. Run load.py first.")

test = load("test.json", EMPTY_STRUCTURE)
test.setdefault(RATER, {"partial": {}, "complete": {}, "non_replaceable": {}})
ai_answers = test[RATER]

# Tasks already classified (to resume where we stopped)
already_done = {task_id for category in ai_answers.values() for task_id in category}
to_do = [t for t in data["tasks"] if str(t["task_id"]) not in already_done]

print(f"{len(already_done)} already classified, {len(to_do)} remaining.\n")

try:
    for i, task in enumerate(to_do, start=1):
        category = classify(task)

        if category is None:
            print(f"[{len(already_done) + i}/{len(data['tasks'])}] {task['title']} -> NO ANSWER, skipped")
            continue

        ai_answers[category][str(task["task_id"])] = task["task"]
        save("test.json", test)  # save after each task

        print(f"[{len(already_done) + i}/{len(data['tasks'])}] {task['title']} -> {category}")
    print("\nDone.")
except anthropic.APIError as e:
    print(f"\nAPI error: {e}\nYour results are saved, run again to resume.")
except KeyboardInterrupt:
    print("\nStopped. Your results are saved.")
