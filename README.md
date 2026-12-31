# Field Data Quality Checker

**A rule-based data quality dashboard that flags suspicious field survey entries — built as an independent portfolio project.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![NumPy](https://img.shields.io/badge/NumPy-1.26%2B-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![pytest](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Data](https://img.shields.io/badge/data-100%25%20synthetic-lightgrey)](#data-and-privacy)

> **Independence notice.** This is a self-directed learning project inspired by the field-operations domain (runners collecting shop surveys). It was **not** commissioned by, and does not use data, systems, or internal knowledge from, any company. Every record in this repository is machine-generated dummy data. No real runner, customer, phone number, photo, shop, or GPS coordinate is included.

---

## At a glance

| | |
|---|---|
| **Problem** | Field survey submissions can be duplicated, geographically inconsistent, or completed implausibly fast — and reviewers have no way to triage them at scale. |
| **Approach** | Four transparent, explainable rules → a 0–100 weighted risk score → a sorted human review queue. |
| **Data** | 1,000 synthetic entries with a fixed random seed, including ~80 intentionally bad records and a dummy ground-truth label. |
| **Output** | Streamlit dashboard with KPI cards, a runner-level flagged-entry chart, a ranked review table, and a downloadable flagged CSV. |
| **Validation** | Precision and recall measured against the synthetic `is_bad` label, plus a pytest suite covering rule logic and the Streamlit upload flow. |
| **Status** | Version 1 complete. Version 2 (perceptual hashing, anomaly detection, FastAPI, SQLite) is planned — see [Roadmap](#roadmap). |

---

## Why this project exists

A field agent's submission has to answer one question for a reviewer: *"Is this worth my time?"* Raw submissions don't answer it. Four cheap signals do:

1. **The same photo was submitted twice** → the visit may not have happened twice.
2. **The submitted GPS is far from the shop's coordinates** → the agent may not have been at the shop.
3. **The survey took under a minute** → it may have been filled from memory, not on site.
4. **One phone number appears under several shop names** → possible bulk or fabricated entries.

None of these *proves* fraud. Each is a **prioritisation signal**, which is why the project outputs a ranked queue with the triggered rules shown next to every score — a reviewer always sees *why* an entry was flagged.

---

## How it works

```
generate_data.py          checker.py                 app.py
─────────────────         ──────────────────         ──────────────────
1,000 synthetic    →      apply 4 rules        →     CSV upload
entries (seed=42)         score 0–100                KPI metrics
+ ~80 bad entries         rank flagged rows          runner chart
+ is_bad label            precision / recall         review table
                                                     flagged CSV download
                                                          │
                                                          ▼
                                                     reviewer triage
```

Each stage is a separate, importable module with no global state, so the rules can be tested without touching the UI and the UI can be tested without regenerating data.

---

## Quality rules

| Rule | Flag column | Detection logic | Risk points |
|---|---|---|---:|
| Duplicate photo | `dup_photo` | The same photo hash appears in more than one entry | 40 |
| GPS distance | `far_gps` | Submitted GPS is more than 200 m from the shop location | 25 |
| Short survey | `too_fast` | Survey duration is less than 60 seconds | 20 |
| Duplicate phone | `dup_phone` | One phone number is associated with multiple shop names | 15 |

**Risk score**

```text
risk_score =
    40 * duplicate_photo
  + 25 * gps_more_than_200m
  + 20 * duration_less_than_60s
  + 15 * duplicate_phone
```

Any entry with **at least one** triggered rule enters the review queue. Points are additive, so an entry that trips all four rules scores the maximum of 100 — deliberate, because multiple independent signals on one record is a much stronger reason to look.

**Design notes worth defending in an interview**

- **Why 40 for duplicate photo?** A repeated photo hash is the hardest signal to explain innocently (camera re-uploads produce a *new* hash), so it carries the most weight.
- **Why 15 for duplicate phone?** A shared phone is often legitimate — the same owner runs two shops. It's a nudge, not an accusation.
- **Why thresholds of 200 m and 60 s?** They are round, explainable, and easy for a non-technical reviewer to reason about. They are configurable constants, not magic numbers buried in the code.

---

## Dashboard

`app.py` is a single-page Streamlit app:

- **CSV upload** with schema validation and a friendly error if required columns are missing.
- **KPI cards** — total entries, entries flagged, and known bad entries (when `is_bad` is present).
- **Runner-level chart** — flagged entries per runner, sorted, so a reviewer can see whether problems cluster on a few agents.
- **Review table** — sorted by `risk_score` descending, with the triggered rule columns visible, so the queue is self-explaining.
- **Download** — flagged entries as CSV for hand-off to a reviewer or a spreadsheet workflow.

Accessibility: every input has a visible label, charts carry descriptive captions/alt text, and no deprecated Streamlit APIs are used.

---

## Evaluation

The generator writes a dummy `is_bad` label, which lets the rules be scored against known ground truth.

```text
precision = true positives / all flagged entries
recall    = true positives / all genuinely bad entries
```

| Metric | Result on the synthetic dataset |
|---|---|
| Flagged entries | `120` |
| True positives | `80` |
| Precision | `66.7%` |
| Recall | `100%` |

**Reproduce:** `python generate_data.py` (fixed seed), then use `checker.py` and `is_bad` to calculate the metrics above.

> ⚠️ **These numbers describe how well the rules reconstruct *my own* synthetic labels. They say nothing about real-world performance and must not be read as a company benchmark.** Real submissions would have far more benign explanations for every rule.

**Why recall is usually high and precision is usually lower here:** the generator plants each bad record by deliberately breaking a rule, so the rules are, by construction, good at finding them. Real data is not generated by the detector — that's the gap Version 2's anomaly detection is meant to narrow.

---

## Data dictionary

> Column names below reflect the intended schema — confirm against `generate_data.py` if you rename anything.

| Column | Created in | Used in | Purpose |
|---|---|---|---|
| `entry_id` | `generate_data.py` | `checker.py`, `app.py` | Unique row identifier / reviewer reference |
| `runner_id` | `generate_data.py` | `app.py` | Groups entries for the runner-level flag chart |
| `shop_name` | `generate_data.py` | `checker.py` (`dup_phone`) | Detects one phone mapped to multiple shops |
| `shop_lat`, `shop_lon` | `generate_data.py` | `checker.py` (`far_gps`) | "True" shop location |
| `submit_lat`, `submit_lon` | `generate_data.py` | `checker.py` (`far_gps`) | GPS captured by the agent at submission |
| `gps_distance_m` | `checker.py` | `app.py` | Great-circle distance in metres, compared to the 200 m threshold |
| `duration_sec` | `generate_data.py` | `checker.py` (`too_fast`) | Time spent on the survey; compared to 60 s |
| `phone` | `generate_data.py` | `checker.py` (`dup_phone`) | Placeholder phone token, not a real number |
| `photo_hash` | `generate_data.py` | `checker.py` (`dup_photo`) | Placeholder image hash for duplicate detection |
| `dup_photo`, `far_gps`, `too_fast`, `dup_phone` | `checker.py` | `app.py` | Boolean rule flags — the "why" behind each score |
| `risk_score` | `checker.py` | `app.py` | 0–100 additive score used to rank the queue |
| `is_bad` | `generate_data.py` | evaluation only | Dummy ground-truth label; never a rule input |

Note the separation: `is_bad` is **only** ever read by the evaluation step, never by the rules. The rules see exactly the evidence a real reviewer would see.

---

## Project structure

```text
Field-Data-Quality-Checker/
│
├── app.py                      # Streamlit dashboard: upload → KPIs → chart → table → CSV download
├── checker.py                  # Core logic: 4 rules, GPS distance, risk score, precision/recall
├── generate_data.py            # Synthetic dataset generator (1,000 rows, fixed seed, ~80 bad rows)
├── entries.csv                 # Generated dummy dataset — safe to commit, 100% synthetic
│
├── quality_checker.ipynb       # Learning notebook: step-by-step exploration of each rule
│
├── tests/
│   ├── test_checker.py         # Unit tests: rule edge cases, score boundaries, metric maths
│   └── test_app.py             # Streamlit AppTest: upload workflow and rendered output
│
├── docs/                       # (or repo root, if kept flat)
│   ├── CASE_STUDY.md           # Problem → approach → results → limitations → business value
│   ├── PROJECT_PROMPT.md       # The full specification this project was built against
│   └── screenshots/            # Dashboard screenshots (roadmap — not added yet)
│
├── requirements.txt            # Pinned dependencies
├── .gitignore                  # Excludes .venv/, __pycache__/, .pytest_cache/, secrets
└── README.md
```

**Why it's split three ways:** `generate_data.py` (data), `checker.py` (logic), `app.py` (presentation). The logic has no Streamlit import and no file I/O, so it is trivially testable and could be dropped behind a FastAPI endpoint or a scheduled batch job later without a rewrite.

---

## Run locally

**Requirements:** Python 3.10+

### 1. Create and activate a virtual environment

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Generate the synthetic dataset

```powershell
python generate_data.py
```

This writes (or refreshes) `entries.csv` deterministically from a fixed seed.


## Architecture
 
```mermaid
flowchart LR
    G["generate_data.py<br/>synthetic data"] --> C[("CSV file")]
    C --> U
 
    subgraph APP["app.py · Streamlit"]
        U["Upload"] --> V{"Required<br/>columns?"}
    end
 
    V -- No --> E["Error message"]
    V -- Yes --> R
 
    subgraph ENGINE["checker.py · rule engine"]
        R["Input rows"] --> R1["Duplicate photo · 40"]
        R --> R2["Distant GPS · 25"]
        R --> R3["Fast survey · 20"]
        R --> R4["Shared phone · 15"]
        R1 & R2 & R3 & R4 --> S["Risk score 0–100"]
    end
 
    S --> Q["Ranked review queue"]
    S --> M["Metrics and runner chart"]
    Q --> D["Download flagged CSV"]
    Q --> H(["Human reviewer decides"])
```
 
**Design choices**
 
- **Rules are separate from the interface**, so they can be tested on their own and reused behind an API later.
- **Every score is explainable**, because the reviewer sees which rules fired.
- **A person makes the final call.** The tool only sets the review order.
- **The evaluation label is never a rule input.** `is_bad` is used only to measure results.
 

### 4. Start the dashboard

```powershell
python -m streamlit run app.py
```

Open the local URL Streamlit prints, then upload `entries.csv`.

**Live demo:** not yet deployed — see [Roadmap](#roadmap).

---

## Tests

```powershell
python -m pytest
```

**Coverage**

| File | What it verifies |
|---|---|
| `tests/test_checker.py` | Duplicate photo repeats; GPS > 200 m; `< 60 s` boundary; duplicate phone across different shops only; same shop + same phone is not flagged. |
| `tests/test_app.py` | Streamlit `AppTest` startup and uploads; missing-column CSV is rejected and stopped; upload without `is_bad` hides known-bad and evaluation metrics. |

Last run: `10 passed in 1.26s` on `Python 3.14.0 / Windows`.

---

## Design decisions & limitations

**Deliberate constraints**

- **Rules over models (for now).** Every flag is explainable in one sentence to a non-technical reviewer. A black-box score in a review queue is very hard to defend to the person whose entry got flagged.
- **Synthetic data only.** Rules are validated against labels I generated, so the metrics verify *the code*, not *the idea*.
- **Deterministic generation.** Fixed seed means anyone can reproduce `entries.csv` exactly.

**Honest limitations**

- **Ground truth is circular.** Because bad rows are created by breaking rules, precision/recall are optimistic by construction.
- **Rule thresholds are assumed, not calibrated.** 200 m and 60 s are reasonable defaults, not values derived from observed field data; real thresholds would need a labelled sample and a cost trade-off between false alarms and missed cases.
- **`dup_photo` is exact-hash matching only.** Re-compressed or cropped re-uploads won't match — hence perceptual hashing on the roadmap.
- **No temporal logic.** The rules can't yet express "this agent was in two cities 12 minutes apart".
- **Duplicate phone is a weak signal alone.** Expect high false-positive rates where one owner runs several shops.
- **Scale.** 1,000 rows is a demo size; nothing here tests performance at production volume.

---

## Data and privacy

This repository contains and processes **synthetic dummy data only**.

- No real runner, customer, phone, photo, shop, or GPS information is used, stored, or derived.
- Phone numbers and photo hashes are generated tokens, not hashed real values.
- The committed `entries.csv` is safe to publish and contains no personal data.
- No credentials, API keys, or paid external services are used anywhere in the project.

---

## Roadmap

### Version 1 — complete

- [x] 1,000 synthetic entries with a reproducible seed
- [x] ~80 intentionally bad entries + dummy `is_bad` label
- [x] Duplicate photo detection
- [x] GPS distance detection (> 200 m)
- [x] Short-duration detection (< 60 s)
- [x] Duplicate-phone detection
- [x] 0–100 weighted risk score
- [x] Precision and recall
- [x] Streamlit dashboard (upload, KPIs, runner chart, sorted queue, CSV download)
- [x] Unit tests + Streamlit AppTest tests
- [x] README, case study, project prompt
- [ ] Public live deployment
- [ ] GitHub screenshot gallery

### Version 2 — planned

- [ ] Perceptual photo hashing (catch re-compressed / cropped duplicates)
- [ ] Impossible-travel detection (agent in two places too close in time)
- [ ] Isolation Forest anomaly detection (catch patterns the rules don't describe)
- [ ] Runner trust score (aggregate per-runner history)
- [ ] QA review queue with persisted reviewer decisions
- [ ] FastAPI service exposing the checks
- [ ] SQLite persistence
- [ ] Automated API and integration tests

---

## Documentation

- **[Case study](CASE_STUDY.md)** — problem, approach, results, limitations, and business value
- **Exploration notebook** — `quality_checker.ipynb`

---

## In 30 seconds

> I built a rule-based data quality dashboard for field survey submissions. Four explainable checks — duplicate photo hash, GPS more than 200 m from the shop, survey under 60 seconds, and one phone number across multiple shops — feed a 0–100 weighted risk score that ranks a reviewer's queue. The logic is isolated in a tested module, the Streamlit UI lets a reviewer upload a CSV, see KPIs and a runner-level flag chart, and export the flagged rows. I evaluated it against a synthetic ground-truth label and I'm explicit that those precision/recall numbers validate the code, not real-world performance. Next I want to add perceptual hashing and impossible-travel detection.

---

## Author

**Saurabh Sen**
Data analyst internship portfolio · Indore, India
"# Data-field-Quality-Checker" 
