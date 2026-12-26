# PySpark Medallion Retail ETL Pipeline

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![PySpark](https://img.shields.io/badge/PySpark-3.5-E25A1C?logo=apachespark&logoColor=white)
![Java](https://img.shields.io/badge/Java-17_Temurin-007396?logo=openjdk&logoColor=white)
![Parquet](https://img.shields.io/badge/Storage-Parquet-50ABF1)
![Pytest](https://img.shields.io/badge/Tested_with-pytest-0A9EDC?logo=pytest&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

A production-structured batch data engineering pipeline built with **PySpark 3.5** and date-partitioned **Parquet**, implementing the **Medallion Architecture** (`Bronze → Silver → Gold`) with explicit schema enforcement, Spark Window deduplication, automated data quality gates, and GitHub Actions CI.

---

## Architecture Overview

```mermaid
flowchart LR
    A[Raw CSV<br/>orders.csv] --> B[Bronze Layer<br/>Explicit StructType +<br/>ingested_at metadata]
    B --> C[Silver Layer<br/>Null/Range Filtering +<br/>Window row_number Dedup]
    C --> D{Quality Gate<br/>src/quality.py}
    D -->|Pass| E[Silver Parquet<br/>Partitioned by order_date]
    E --> F[Gold Layer<br/>Daily Regional &<br/>Category KPI Parquet]
```

---

## Key Engineering Highlights

- **Bronze Layer** (`src/schemas.py`, `src/pipeline.py`): Enforces explicit `StructType` definitions on ingestion instead of schema inference, stamping every record with `ingested_at` metadata.
- **Silver Layer** (`src/pipeline.py`): Filters malformed rows (null keys, non-positive quantities/prices), deduplicates retry events deterministically via `Window.partitionBy("order_id").orderBy(F.col("order_timestamp").desc_nulls_last())`, standardizes string casing/whitespace, and writes `order_date`-partitioned Parquet.
- **Automated Quality Gate** (`src/quality.py`): Computes a `QualityReport` dataclass validating non-empty row counts, zero null critical keys (`order_id`, `customer_id`), and strictly positive `gross_revenue` before promoting data to Gold.
- **Gold Layer** (`src/pipeline.py`): Builds daily regional and category-level analytical metrics (`total_orders`, `unique_customers`, `units_sold`, `total_revenue`, `avg_order_value`).
- **Automated CI** (`tests/test_pipeline.py`, `.github/workflows/ci.yml`): Runs end-to-end `pytest` verification on every push using Ubuntu runners with Temurin Java 17 and Python 3.11.

---

## 500,000-Row Benchmark Results

Evaluated on a **500,000-row** synthetic retail order dataset (with **4%** injected duplicate order retries, null keys, and invalid negative quantities) in `local[*]` mode:

| Pipeline Stage | Row Count | Storage Footprint | Execution Time | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Raw CSV Input** | 500,000 | 33.30 MB | — | Uncompressed flat CSV with duplicates & bad records |
| **Bronze Parquet** | 500,000 | 11.75 MB | 17.91s | Explicit `StructType` enforced + `ingested_at` audit column |
| **Silver Parquet** | 476,386 | 14.91 MB | 23.03s | Stripped 23,614 duplicate/invalid rows; partitioned by `order_date` |
| **Gold KPI Parquet** | 900 | 0.02 MB | 8.61s | Daily regional & category business aggregations |
| **End-to-End Total** | — | **2.23x reduction** | **49.55s** | **10,090 rows/sec** sustained throughput; `QualityReport.passed = True` |

---

## Project Structure

```text
pyspark-medallion-etl-pipeline/
├── .github/workflows/
│   └── ci.yml              # GitHub Actions: Python 3.11 + Java 17 + pytest
├── src/
│   ├── schemas.py          # Explicit PySpark StructType schemas
│   ├── quality.py          # QualityReport & automated validation gate
│   └── pipeline.py         # Bronze -> Silver -> Gold ETL pipeline
├── tests/
│   └── test_pipeline.py    # End-to-end pytest verification
├── requirements.txt
└── README.md
```

---

## Running Locally & Testing

```bash
pip install -r requirements.txt
pytest -v
```

---

## Tech Stack

| Layer | Tools |
| :--- | :--- |
| **Compute / ETL** | PySpark 3.5, Python 3.11, Temurin Java 17 |
| **Storage Format** | Raw CSV → Date-Partitioned Parquet |
| **Data Quality** | Custom `QualityReport` dataclass gate |
| **Testing & CI** | `pytest`, GitHub Actions |

---

Built by **Begari Raju** — [github.com/rajub397](https://github.com/rajub397)
