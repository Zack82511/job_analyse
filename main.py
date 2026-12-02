"""Exploration script: list the jobs in task_statements.csv and the office jobs (SOC family 43)."""
import pandas as pd

df = pd.read_csv("task_statements.csv")
df.columns = df.columns.str.replace(" ", "_")

jobs = sorted(df["Title"].unique())
print(len(jobs))

df["family"] = df["O*NET-SOC_Code"].str[:2]

office = df[df["family"] == "43"]
print(office["Title"].nunique(), len(office))
print(sorted(office["Title"].unique()))
