import pandas as pd

df = pd.read_csv("task_statements.csv")
print(df.shape)
df.columns = df.columns.str.replace(" ", "_")
jobs = {}



def add(Task):
    if Task.Title not in jobs:
        jobs[Task.Title] = []

    jobs[Task.Title].append({
            "Task_ID": Task.Task_ID,
            "Task_Description": Task.Task,
            "Task_Type": Task.Task_Type,
            "Task_Date": Task.Date,
            "Task_Incumbents_Responding": Task.Incumbents_Responding,
            "Task_Domain_Source": Task.Domain_Source
        })

for Task in df.itertuples():
    add(Task)

print(jobs)