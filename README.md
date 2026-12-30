# Field Data Quality Checker

An end-to-end data quality dashboard that identifies suspicious field survey entries using synthetic GPS, photo, duration, and phone data.

Built as a portfolio project for a data analyst internship at **Anaxee Digital Runners, Indore**.

## Project overview

Field agents submit shop survey entries that may contain duplicate, incorrect, or incomplete information. This project demonstrates how rule-based checks can help prioritize entries for review.

**Current scope**

- Generates 1,000 synthetic entries
- Applies four data quality rules
- Calculates a 0-100 risk score
- Shows precision and recall against generated ground-truth labels
- Provides a Streamlit review dashboard
- Keeps the current dataset and documentation free of real personal data

## Quality rules

| Rule | Flag name | Detection logic | Risk points |
|---|---|---:|---:|
| Duplicate photo | `dup_photo` | Same photo hash appears in more than one entry | 40 |
| GPS distance | `far_gps` | Submitted GPS location is more than 200 meters from the shop location | 25 |
| Short survey | `too_fast` | Survey duration is less than 60 seconds | 20 |
| Duplicate phone | `dup_phone` | A phone number is associated with multiple shop names | 15 |

The risk score is the sum of the triggered rule points:

```text
risk_score =
  40 * duplicate_photo
  + 25 * gps_more_than_200m
  + 20 * duration_less_than_60s
  + 15 * duplicate_phone
```

An entry with at least one triggered rule appears in the review queue.

## Tech stack

- Python
- Pandas
- NumPy
- Streamlit
- pytest

## Project structure

```text
Field-Data-Quality-Checker/
|-- app.py                 # Streamlit dashboard
|-- checker.py             # Quality-check and risk-score logic
|-- generate_data.py       # Synthetic 1,000-row dataset generator
|-- entries.csv            # Generated dummy data
|-- quality_checker.ipynb  # Learning and exploration notebook
|-- tests/
|   |-- test_app.py
|   `-- test_checker.py
|-- requirements.txt
`-- README.md
```

## Run locally

### 1. Create and activate a virtual environment

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Generate dummy data

```powershell
python generate_data.py
```

### 4. Start the dashboard

```powershell
python -m streamlit run app.py
```

Open the local URL shown by Streamlit and upload `entries.csv`.

## Evaluation

The generated dataset includes a dummy `is_bad` ground-truth label.

- **Precision**: percentage of flagged entries that are genuinely bad
- **Recall**: percentage of genuinely bad entries found by the rules

```text
precision = true positives / all flagged entries
recall    = true positives / all genuinely bad entries
```

These metrics are for validating the demo rules and should not be treated as company performance estimates.

## Tests

Run the complete test suite:

```powershell
python -m pytest
```

The tests cover the quality rule logic and a Streamlit upload workflow.

## Data and privacy

This project contains and processes **synthetic dummy data only**. It does not use real runner, customer, phone, photo, shop, or GPS information.

## Version roadmap

### Version 1

- [x] 1,000 synthetic entries
- [x] Duplicate photo detection
- [x] GPS distance detection
- [x] Short-duration detection
- [x] Duplicate-phone detection
- [x] Risk score
- [x] Precision and recall
- [x] Streamlit dashboard
- [ ] Public live deployment
- [ ] GitHub screenshot gallery

### Version 2

- [ ] Perceptual photo hashing
- [ ] Impossible-travel detection
- [ ] Isolation Forest anomaly detection
- [ ] Runner trust score
- [ ] QA review queue
- [ ] FastAPI service
- [ ] SQLite persistence
- [ ] Automated API tests
