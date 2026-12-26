# Personal Expense & Transaction Anomaly Detector

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Isolation_Forest-F7931E?logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Features-150458?logo=pandas&logoColor=white)
![Pytest](https://img.shields.io/badge/Tested_with-pytest-0A9EDC?logo=pytest&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

An unsupervised machine learning pipeline that flags unusual spending in personal expense logs using **Isolation Forest** and **Pandas** behavioral features—without needing labeled training data.

---

## Pipeline Architecture

```mermaid
flowchart LR
    A[Synthetic Logs<br/>transactions.csv] --> B[Feature Engineering<br/>Category Ratio & Time]
    B --> C[Isolation Forest<br/>n_estimators=150]
    C --> D[Flagged Anomalies<br/>anomalies.csv]
    C --> E[Threshold Evaluation<br/>src/evaluate.py]
```

---

## Synthetic Dataset (`src/data_generator.py`)

Generates **1,200 normal transactions** and **36 injected anomalies** (**1,236 total**) across 7 categories (`Groceries`, `Dining`, `Transport`, `Utilities`, `Shopping`, `Entertainment`, `Healthcare`):

| Column | Type | Description |
| :--- | :--- | :--- |
| `transaction_id` | `string` | Unique ID (`TXN-00001`) |
| `timestamp` | `datetime64` | Transaction date and time |
| `category` | `string` | Spending category |
| `merchant` | `string` | Merchant mapped to the category |
| `amount` | `float` | Transaction amount (`> 0`) |
| `is_anomaly` | `int` | Ground-truth label (`0`/`1`, hidden during training) |

**Injected anomaly types:** High-amount spikes (`$400`–`$1,500`) and late-night spending (`01:00 AM`–`03:59 AM`).

---

## Contamination Sensitivity Benchmark

| Contamination | Flagged | Precision | Recall | F1-Score |
| :---: | :---: | :---: | :---: | :---: |
| `0.02` | 25 | 100.00% | 69.44% | 81.97% |
| **`0.03` (default)** | **38** | **94.74%** | **100.00%** | **97.30%** |
| `0.05` | 62 | 58.06% | 100.00% | 73.47% |

Setting `contamination=0.03` aligns closely with the injected anomaly rate (~2.9%), balancing precision and recall without excessive false positives.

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
│   └── evaluate.py             # Contamination sensitivity benchmark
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
