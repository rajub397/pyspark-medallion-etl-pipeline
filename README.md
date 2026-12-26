# Cricket Score Forecasting Engine

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Random_Forest-F7931E?logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Feature_Engineering-150458?logo=pandas&logoColor=white)
![Joblib](https://img.shields.io/badge/Artifact-Joblib-2C5BB4)

An end-to-end **IPL 1st-innings score forecasting pipeline** built with Scikit-Learn **Random Forest**, match-grouped validation (`GroupShuffleSplit`), and leak-free `ColumnTransformer` preprocessing.

---

## System Architecture

```mermaid
flowchart LR
    A[Ball-by-Ball Logs<br/>data/ipl_data.csv] --> B[Feature Engineering<br/>features.py]
    B --> C[GroupShuffleSplit<br/>train_and_evaluate.py]
    C --> D[Scikit-Learn Pipeline<br/>ColumnTransformer + RF]
    D --> E[Serialized Artifact<br/>ipl_score_pipeline.joblib]
    E --> F[CLI Inference<br/>predict.py]
```

---

## Evaluation & Sample Inference

| Metric | Value |
| :--- | :---: |
| **Baseline MAE / R²** | 15.96 runs / -0.0321 |
| **Test MAE** | **15.03 runs** |
| **Test RMSE** | **19.83 runs** |
| **Test R²** | **0.0363** |

**Sample CLI Output** (`outputs/sample_run.txt`):
- **Current State:** `112/2` in `12.4` overs (Last 5: `48/1`)
- **Projected 1st Innings Total:** **165 runs** (`165.19`)

---

## Project Structure

```text
cricket-score-forecasting-engine/
├── data/
│   └── ipl_data.csv            # Historical IPL match dataset
├── outputs/
│   └── sample_run.txt          # Sample inference output
├── features.py                 # Match-state & rolling 5-over features
├── train_and_evaluate.py       # Match-grouped training & evaluation
├── predict.py                  # Live-match CLI score inference
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Usage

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
| **Modeling** | Scikit-Learn (`RandomForestRegressor`, `ColumnTransformer`, `GroupShuffleSplit`) |
| **Serialization** | `joblib` (`ipl_score_pipeline.joblib`) |
| **Interface** | CLI (`predict.py`) |

---

Built by **Begari Raju** — [github.com/rajub397](https://github.com/rajub397)
