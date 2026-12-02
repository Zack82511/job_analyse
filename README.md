# Job Analyse — How replaceable by AI are office tasks?

This project compares how a **human** and an **AI (Claude)** judge the replaceability of
real job tasks by AI.

It takes 100 random tasks from office and administrative jobs in the
[O\*NET](https://www.onetcenter.org/) database. Each task is classified on a 3-point scale:

| Score | Category                  | Key in `test.json` |
|-------|---------------------------|--------------------|
| 1     | Completely replaceable    | `complete`         |
| 2     | Partially replaceable     | `partial`          |
| 3     | Non-replaceable           | `non_replaceable`  |

Then the two sets of answers are compared with agreement statistics.

## How it works

```
task_statements.csv ──load.py──▶ data.json ──┬─ test.py ────▶ test.json ["Zack"] ──┐
   (O*NET tasks)                (100 tasks)  └─ test_AI.py ─▶ test.json ["AI"]   ──┴─ compare.py ──▶ stats + disagreements.csv
```

1. **`load.py`** reads `task_statements.csv` (O\*NET 31.0). It keeps only the jobs of
   SOC family 43 (*Office and Administrative Support*, 975 tasks) and takes a random
   sample of 100 tasks (`random_state=42`, so the sample is reproducible). It writes
   the sample to `data.json`.
2. **`test.py`** shows each task in the terminal and asks you to classify it
   (`1`, `2`, `3`, or `q` to quit). Your answers go in `test.json` under the `"Zack"` key.
   The file is saved after each answer, so you can stop and resume later.
3. **`test_AI.py`** sends each task to Claude through the Anthropic API. Claude
   gets one tool per category (`complete`, `partial`, `non_replaceable`) and must call
   exactly one. The system prompt asks it to use two criteria: the risk if the task is
   done badly, and what AI can do with today's technology. Answers go in `test.json`
   under the `"AI"` key. You can also stop (Ctrl+C) and resume.
4. **`compare.py`** compares the tasks classified by both raters and prints:
   - the distribution of answers for each rater,
   - the raw agreement,
   - Cohen's kappa and linear weighted kappa (the scale is ordinal),
   - the mean score of each rater (lower = more replaceable),
   - the confusion matrix.

   It also writes every disagreement to `disagreements.csv`, largest gaps first.

`main.py` is a small exploration script that lists the jobs in the dataset.

## Results so far

On the 100 tasks:

| Metric                    | Value |
|---------------------------|-------|
| Raw agreement             | 47 %  |
| Cohen's kappa             | 0.13  |
| Weighted kappa (linear)   | 0.22  |
| Mean score — human        | 2.17  |
| Mean score — AI           | 1.70  |

The AI judges tasks as **more replaceable** than the human does. It classified only 6
tasks as non-replaceable, against 31 for the human.

## Setup

Requirements: Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`test_AI.py` needs an Anthropic API key:

```bash
export ANTHROPIC_API_KEY="your-key"
```

## Usage

Run the scripts from the project folder, in this order:

```bash
python load.py       # only needed if data.json does not exist
python test.py       # classify the tasks yourself
python test_AI.py    # let Claude classify the tasks
python compare.py    # compare the two
```

To change the name of the human rater, edit `RATER` in `test.py` (and the `"Zack"`
key in `compare.py`). To use another model, edit `MODEL` in `test_AI.py`.

## Files

| File                   | Content                                                |
|------------------------|--------------------------------------------------------|
| `task_statements.csv`  | Raw O\*NET 31.0 task statements (all jobs)             |
| `data.json`            | The 100-task sample and its metadata                   |
| `test.json`            | Human and AI classifications                           |
| `disagreements.csv`    | Tasks where the human and the AI disagree              |

## Data source

Task data comes from the O\*NET 31.0 Database by the U.S. Department of Labor,
Employment and Training Administration (USDOL/ETA), used under the
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license.
O\*NET® is a trademark of USDOL/ETA.
