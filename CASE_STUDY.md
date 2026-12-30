# Case Study: Field Data Quality Checker

## 1. Business context

Field-based survey operations can generate a high volume of entries. Teams need to identify entries that may contain duplicate proof, incorrect locations, unusually short surveys, or conflicting phone information.

In this hypothetical portfolio scenario, a field operations team receives 1,000 runner entries. Only dummy data is used. The project estimates how rule-based checks can create a manageable review queue and surface suspicious entries.

> This is an independent learning project. It does not claim that Anaxee Digital Runners uses these rules or has the displayed data-quality problem.

## 2. X-Y-Z summary

| X | Y | Z |
|---|---|---|
| Built a synthetic field-survey dataset with 1,000 entries and four quality defects | Applied Pandas and NumPy rules for duplicate photos, GPS distance, survey duration, and duplicate phones | Produced a 120-entry review queue with 80 true positives, 40 false positives, 66.7% precision, and 100% recall |

## 3. Problem statement

Reviewing every field entry manually can waste analyst and QA time. A scorecard can reduce the queue, but it must balance missed suspicious entries against false alerts.

The project therefore answers:

- Which entries should a QA team review first?
- How can multiple rule failures become a single risk score?
- Which entries are safe to deprioritize?
- How effective is the rule set on known synthetic labels?

## 4. Dataset

The generator created 1,000 dummy entries with a fixed seed of 42.

| Column | Meaning |
|---|---|
| `entry_id` | Unique entry identifier |
| `runner_id` | Synthetic runner identifier |
| `shop_name` | Dummy shop name |
| `phone` | Synthetic phone identifier |
| `shop_lat` / `shop_lon` | Reference shop coordinates |
| `submit_lat` / `submit_lon` | Submitted runner coordinates |
| `duration_sec` | Survey duration in seconds |
| `photo_hash` | Dummy photo identifier |
| `is_bad` | Synthetic ground-truth label |

The data is entirely artificial. No phone numbers, GPS locations, runners, shops, photos, or customers correspond to real people.

## 5. Quality rules

### Duplicate photo

An entry is flagged when its photo hash is duplicated. Because entries use dummy hashes, this demonstrates a hash-based duplicate check rather than real image comparison.

- Weight: 40
- Synthetic entries detected: 40

### GPS distance

The Haversine formula calculates the great-circle distance between the shop and submitted coordinates. Submissions more than 200 meters away are flagged.

- Weight: 25
- Synthetic entries detected: 20

### Short survey

Surveys completed in less than 60 seconds are flagged.

- Weight: 20
- Synthetic entries detected: 20

### Duplicate phone

An entry is flagged when the same phone is associated with more than one shop name.

- Weight: 15
- Synthetic entries detected: 40

## 6. Risk scoring

| Signal | Points |
|---|---:|
| Duplicate photo | 40 |
| GPS distance above 200 m | 25 |
| Duration below 60 seconds | 20 |
| Duplicate phone across shop names | 15 |
| Maximum possible score | 100 |

The dashboard sorts entries from the highest score to the lowest score. The score is designed for review prioritization, not as an accusation or a final judgment.

## 7. Evaluation

Using the generated `is_bad` labels:

| Metric | Result |
|---|---:|
| Total entries | 1,000 |
| Known bad entries | 80 |
| Flagged entries | 120 |
| True positives | 80 |
| False positives | 40 |
| False negatives | 0 |
| Precision | 66.7% |
| Recall | 100% |

**Precision**

```text
80 true positives / 120 flagged entries = 66.7%
```

**Recall**

```text
80 true positives / 80 known bad entries = 100%
```

The recall result is strong because the synthetic generator intentionally distributes all 80 bad entries across the four rules. The 66.7% precision shows that review automation can prioritize work but cannot eliminate false alerts.

This metric result belongs only to the synthetic dataset. It cannot predict real-world performance without representative ground-truth data.

## 8. Dashboard

The Streamlit application provides:

- CSV upload
- Total-entry metric
- Flagged-entry metric
- Known-bad metric
- Precision and recall summary
- Runner-level flagged-entry chart
- Sortable review table
- Risk score progress display
- Downloadable flagged CSV

The dashboard uses an upload workflow, so no real database or external service is required in Version 1.

## 9. Implementation

### Data generation

`generate_data.py` creates the 1,000-row synthetic dataset with a fixed NumPy random seed.

### Quality logic

`checker.py` copies the input data and adds four Boolean rule columns plus `risk_score`.

### Dashboard

`app.py` uploads the CSV, caches the loaded DataFrame, executes the quality rules, and renders the review experience.

### Testing

Pytest tests cover:

- The quality-rule logic
- The Streamlit app startup
- CSV upload and review-table rendering

Current test status: **3 tests passed**.

## 10. Business value

In a real review process, this approach could:

- Reduce the number of entries reviewed manually
- Surface high-risk entries earlier
- Help QA teams compare runners and rule types
- Create consistent, auditable review criteria
- Record why an entry was flagged
- Reduce repeated or time-consuming checks

It should support human reviewers, not replace final QA decisions.

## 11. Limitations

- The photo check compares string hashes, not real image content.
- The synthetic labels are not representative of real field behavior.
- The duplicate-phone rule can overcount when two legitimate shop names share an exceptional number.
- GPS accuracy can be affected by weak signals and device settings.
- A fixed risk model may not match local operations.
- The dashboard does not include user authentication or persistent review decisions.

## 12. Version 2 improvements

Planned enhancements include:

- Perceptual photo hashes
- Impossible-travel calculation
- Isolation Forest anomaly detection
- Runner trust scores
- QA review queue
- Reviewer decisions and audit history
- FastAPI service
- SQLite persistence
- API and integration tests

## 13. Resume bullet

Built a Streamlit dashboard that processes 1,000 synthetic field entries through four Pandas/NumPy quality rules, calculates a 0-100 risk score, and identifies 80 suspicious entries for review with 66.7% precision and 100% recall.

## 14. Interview answer

I built a synthetic field data quality checker to demonstrate how analysts can turn inconsistent operational data into a prioritized QA workflow. I generated 1,000 records, calculated GPS distance with Haversine, added duplicate-photo, duplicate-phone, and short-duration checks, and assigned weighted risk points. I then exposed the sorted review queue in Streamlit and measured precision and recall against known labels. The project achieved 66.7% precision and 100% recall on its synthetic dataset. I used it to demonstrate that automation can reduce manual screening but should still route uncertain cases to human review.
