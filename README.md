# Cricket Score Forecasting Engine

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Random_Forest-F7931E?logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data_Pipeline-150458?logo=pandas&logoColor=white)
![Joblib](https://img.shields.io/badge/Model-Joblib-2C5BB4)

An end-to-end **IPL 1st-innings score forecasting pipeline** using Scikit-Learn **Random Forest**, match-grouped validation (`GroupShuffleSplit`), and leak-free `ColumnTransformer` preprocessing—complete with CLI inference for live match states.

---

## System Architecture

```mermaid
flowchart LR
    A[Ball-by-Ball Logs<br/>data/ipl_data.csv] --> B[Feature Engineering<br/>features.py]
    B --> C[Match-Grouped Split<br/>GroupShuffleSplit]
    C --> D[Pipeline Training<br/>ColumnTransformer + RF]
    D --> E[Saved Artifact<br/>ipl_score_pipeline.joblib]
    E --> F[CLI Forecast<br/>predict.py]
```

---

## Model Evaluation & Sample Forecast

Evaluated via `train_and_evaluate.py`:

| Model / Metric | Value |
| :--- | :---: |
| **Baseline MAE / R²** | 15.96 runs / -0.0321 |
| **Test MAE** | **15.03 runs** |
| **Test RMSE** | **19.83 runs** |
| **Test R²** | **0.0363** |

**Sample CLI Inference** (`outputs/sample_run.txt`):
- **Matchup:** Kolkata Knight Riders vs Royal Challengers Bangalore
- **Current State:** `112/2` in `12.4` overs (Last 5: `48/1`)
- **Projected 1st Innings Total:** **165 runs** (`165.19`)

---

## Project Structure

```text
cricket-score-forecasting-engine/
├── data/
│   └── ipl_data.csv            # Historical IPL ball-by-ball dataset
├── outputs/
│   └── sample_run.txt          # Captured CLI forecast output
├── features.py                 # Match-state & rolling 5-over features
├── train_and_evaluate.py       # Match-grouped split, training & metrics
├── predict.py                  # Live-match CLI score inference
├── requirements.txt            # Python dependencies
├── .gitignore
└── README.md
```

---

## Quick Start

```bash
pip install -r requirements.txt
python train_and_evaluate.py
python predict.py
```

---

## Tech Stack

| Layer | Tools |
| :--- | :--- |
| **Language** | Python |
| **ML Pipeline** | Scikit-Learn (`RandomForestRegressor`, `ColumnTransformer`, `GroupShuffleSplit`) |
| **Serialization** | `joblib` (`ipl_score_pipeline.joblib`) |
| **Interface** | CLI (`predict.py`) |

---

Built by **Begari Raju** — [github.com/rajub397](https://github.com/rajub397)
