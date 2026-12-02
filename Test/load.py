"""Create data.json: a random sample of 100 tasks from office jobs (SOC family 43).

Run it once, in the folder that contains task_statements.csv.
The sample is fixed (random_state=42), so the result is reproducible.
"""
import json

import pandas as pd

NB_TASKS = 100
SEED = 42

df = pd.read_csv("task_statements.csv")
df.columns = df.columns.str.replace(" ", "_")

# Family 43 = Office and Administrative Support (first two digits of the code)
office = df[df["O*NET-SOC_Code"].str[:2] == "43"]
sample = office.sample(NB_TASKS, random_state=SEED)

data = {
    "meta": {
        "source": "O*NET 31.0, task_statements.csv",
        "filter": "O*NET-SOC_Code starts with 43",
        "nb_tasks_available": len(office),
        "nb_tasks_sample": NB_TASKS,
        "random_state": SEED,
    },
    "tasks": [
        {
            "task_id": int(row.Task_ID),
            "title": row.Title,
            "task": row.Task,
        }
        for row in sample.itertuples()
    ],
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"data.json created: {len(data['tasks'])} tasks out of {len(office)} available.")
