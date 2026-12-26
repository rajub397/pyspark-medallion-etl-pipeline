# Personal Expense & Transaction Anomaly Detector

![CI Pipeline](https://github.com/rajub397/expense-anomaly-detector/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Isolation_Forest-F7931E?logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Features-150458?logo=pandas&logoColor=white)
![Pytest](https://img.shields.io/badge/Tested_with-pytest-0A9EDC?logo=pytest&logoColor=white)

An unsupervised machine learning pipeline that flags unusual spending in personal expense logs using **Isolation Forest** and **Pandas** behavioral features—no labeled training data required.

---

## Pipeline Architecture

```mermaid
flowchart LR
    A[Synthetic Logs<br/>transactions.csv] --> B[Feature Engineering<br/>Category Ratio & Time]
    B --> C[Isolation Forest<br/>n_estimators=150]
    C --> D[Flagged Spending<br/>anomalies.csv]
    C --> E[Threshold Sensitivity<br/>src/evaluate.py]
```

---

## Contamination Sensitivity Benchmark

Evaluated with `IsolationForest(n_estimators=150)` on **1,236 transactions** (36 injected anomalies across 7 categories):

| Contamination | Flagged | Precision | Recall | F1-Score |
| :---: | :---: | :---: | :---: | :---: |
| `0.02` | 25 | 100.00% | 69.44% | 81.97% |
| **`0.03` (default)** | **38** | **94.74%** | **100.00%** | **97.30%** |
| `0.05` | 62 | 58.06% | 100.00% | 73.47% |

Setting `contamination=0.03` closely matches the ~2.9% injected anomaly rate, balancing precision and recall while keeping false positives low.

---

## Synthetic Dataset Schema (`src/data_generator.py`)

Generates **1,200 normal transactions** and **36 anomalies** across `Groceries`, `Dining`, `Transport`, `Utilities`, `Shopping`, `Entertainment`, and `Healthcare`:

| Column | Type | Description |
| :--- | :--- | :--- |
| `transaction_id` | `string` | Unique ID (`TXN-00001`) |
| `timestamp` | `datetime64` | Transaction date and time |
| `category` | `string` | Spending category |
| `merchant` | `string` | Merchant mapped to the category |
| `amount` | `float` | Transaction amount (`> 0`) |
| `is_anomaly` | `int` | Ground-truth label (`0` = normal, `1` = anomaly; hidden during training) |

**Injected anomaly types:** High-amount spikes (`$400`–`$1,500`) and late-night spending (`01:00 AM`–`03:59 AM`).

---

## Project Structure

```text
expense-anomaly-detector/
├── .github/workflows/ci.yml    # GitHub Actions CI workflow
├── src/
│   ├── __init__.py
│   ├── config.py               # Categories, merchants & random seed
│   ├── data_generator.py       # Sample expense data generator
│   ├── features.py             # Category spend ratios & time features
│   ├── detector.py             # Isolation Forest detector + CLI
│   └── evaluate.py             # Contamination threshold sensitivity
├── tests/
│   ├── test_ingestion.py       # Schema & row-count validation
│   └── test_detector.py        # End-to-end Isolation Forest tests
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Setup & Usage

```bash
pip install -r requirements.txt
python -m src.data_generator
python -m src.detector
python -m src.evaluate
python -m pytest -v
```

---

Built by **Begari Raju** — [github.com/rajub397](https://github.com/rajub397)
