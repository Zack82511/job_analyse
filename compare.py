"""Compare your classifications (Zack) with the AI's in test.json.

Scale: 1 = completely replaceable, 2 = partially replaceable, 3 = non-replaceable.
Only compares tasks classified by both. Also writes disagreements.csv.
"""
import json

import pandas as pd

SCORES = {"complete": 1, "partial": 2, "non_replaceable": 3}
NAMES = {1: "1 complete", 2: "2 partial", 3: "3 non-replaceable"}

with open("test.json", encoding="utf-8") as f:
    test = json.load(f)
with open("data.json", encoding="utf-8") as f:
    data = json.load(f)
info = {str(t["task_id"]): t for t in data["tasks"]}


def scores_of(name):
    """Return {task_id: score} for one rater ("Zack" or "AI")."""
    return {
        task_id: SCORES[category]
        for category, tasks in test[name].items()
        for task_id in tasks
    }


zack = scores_of("Zack")
ai = scores_of("AI")
print(f"Classified by you: {len(zack)} | by the AI: {len(ai)}")

common = sorted(set(zack) & set(ai))
if not common:
    raise SystemExit("No task classified by both of you. Run the AI classification first.")
print(f"Tasks compared: {len(common)}\n")

df = pd.DataFrame(
    {"task_id": common, "zack": [zack[i] for i in common], "ai": [ai[i] for i in common]}
)

# 1. Distribution of each rater's answers
print("Distribution of answers")
distribution = pd.DataFrame(
    {"Zack": df["zack"].value_counts(), "AI": df["ai"].value_counts()}
).reindex([1, 2, 3]).fillna(0).astype(int)
distribution.index = [NAMES[i] for i in distribution.index]
print(distribution, "\n")

# 2. Raw agreement
agreement = (df["zack"] == df["ai"]).mean()
print(f"Raw agreement: {agreement:.0%} ({(df['zack'] == df['ai']).sum()} out of {len(df)})")

# 3. Cohen's kappa (agreement beyond chance) and weighted kappa (the scale is ordinal)
p_zack = df["zack"].value_counts(normalize=True).reindex([1, 2, 3]).fillna(0)
p_ai = df["ai"].value_counts(normalize=True).reindex([1, 2, 3]).fillna(0)
observed = pd.crosstab(df["zack"], df["ai"], normalize=True).reindex(
    index=[1, 2, 3], columns=[1, 2, 3]
).fillna(0)

pe = sum(p_zack[k] * p_ai[k] for k in (1, 2, 3))
kappa = (agreement - pe) / (1 - pe) if pe < 1 else float("nan")

d_obs = d_exp = 0.0
for i in (1, 2, 3):
    for j in (1, 2, 3):
        weight = abs(i - j) / 2
        d_obs += weight * observed.loc[i, j]
        d_exp += weight * p_zack[i] * p_ai[j]
weighted_kappa = 1 - d_obs / d_exp if d_exp > 0 else float("nan")

print(f"Cohen's kappa: {kappa:.2f}")
print(f"Weighted kappa (linear): {weighted_kappa:.2f}")

# 4. Bias: who judges tasks as more replaceable? (lower score = more replaceable)
print(f"\nMean score — Zack: {df['zack'].mean():.2f} | AI: {df['ai'].mean():.2f}")
if df["ai"].mean() < df["zack"].mean():
    print("-> The AI judges tasks as more replaceable than you do.")
elif df["ai"].mean() > df["zack"].mean():
    print("-> The AI judges tasks as less replaceable than you do.")

# 5. Confusion matrix (rows = you, columns = AI)
print("\nMatrix (rows = Zack, columns = AI)")
matrix = pd.crosstab(df["zack"], df["ai"]).reindex(index=[1, 2, 3], columns=[1, 2, 3]).fillna(0).astype(int)
matrix.index = [f"Zack {NAMES[i]}" for i in matrix.index]
matrix.columns = [f"AI {NAMES[j]}" for j in matrix.columns]
print(matrix)

# 6. Disagreements, largest gaps first
df["gap"] = (df["zack"] - df["ai"]).abs()
df["job"] = df["task_id"].map(lambda i: info[i]["title"])
df["task"] = df["task_id"].map(lambda i: info[i]["task"])
disagreements = df[df["gap"] > 0].sort_values("gap", ascending=False)
disagreements[["task_id", "job", "task", "zack", "ai", "gap"]].to_csv(
    "disagreements.csv", index=False, encoding="utf-8"
)
print(f"\n{len(disagreements)} disagreements saved to disagreements.csv")
for row in disagreements.head(5).itertuples():
    print(f"- [{row.job}] {row.task}\n  Zack={row.zack}, AI={row.ai}")
