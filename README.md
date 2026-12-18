# PySpark Medallion Retail ETL Pipeline

A production-structured batch data engineering pipeline built with **PySpark 3.5** and **date-partitioned Parquet** implementing the three-tier **Medallion Architecture (`Bronze → Silver → Gold`)** with explicit schema enforcement, Spark `Window` deduplication, automated data quality gates, and GitHub Actions CI.

## Architecture Overview

```text
Raw CSV Logs (orders.csv)
       │
       ▼  [Bronze Layer: Explicit StructType Schema + Ingestion Timestamp]
data/bronze/ (Parquet)
       │
       ▼  [Silver Layer: Null/Range Filtering + Window row_number() Dedup + Standardization]
   QualityGate (QualityReport Assertions: Row Count, Zero Null Keys, Positive Revenue)
       │
       ▼  [Partitioned by order_date]
data/silver/order_date=YYYY-MM-DD/ (Parquet)
       │
       ▼  [Gold Layer: Multi-Grain Daily Regional & Category KPI Aggregations]
data/gold/ (Analytical KPI Parquet)
```


## Key Engineering Highlights

* **Bronze Layer (`src/schemas.py`, `src/pipeline.py`):** Enforces explicit `StructType` definitions on ingestion rather than relying on fragile schema inference, stamping each record with `ingested_at` metadata.
* **Silver Layer (`src/pipeline.py`):** Filters malformed rows (`null` keys or non-positive quantities/prices), deduplicates retry events deterministically using `Window.partitionBy("order_id").orderBy(F.col("order_timestamp").desc_nulls_last())`, standardizes string casing/whitespace, and writes `order_date`-partitioned Parquet.
* **Automated Quality Gate (`src/quality.py`):** Computes a `QualityReport` dataclass validating non-empty row counts, zero null critical keys (`order_id`, `customer_id`), and strictly positive `gross_revenue` before promoting data to Gold.
* **Gold Layer (`src/pipeline.py`):** Produces daily regional and category-level analytical metrics (`total_orders`, `unique_customers`, `units_sold`, `total_revenue`, `avg_order_value`).
* **Automated CI (`tests/test_pipeline.py`, `.github/workflows/ci.yml`):** Executes end-to-end `pytest` verification on every push using Ubuntu runners with Temurin Java 17 and Python 3.11.

## 500,000-Row Benchmark Results

Evaluated on a 500,000-row synthetic retail order dataset (with 4% injected duplicate order retries, null keys, and invalid negative quantities) in `local[*]` mode:

| Pipeline Stage | Row Count | Storage Footprint | Execution Time | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Raw CSV Input** | 500,000 | 33.30 MB | — | Uncompressed flat CSV with duplicates & bad records |
| **Bronze Parquet** | 500,000 | 11.75 MB | 17.91s | Explicit `StructType` enforced + `ingested_at` audit column |
| **Silver Parquet** | 476,386 | 14.91 MB | 23.03s | Stripped 23,614 duplicate/invalid rows; partitioned by `order_date` |
| **Gold KPI Parquet** | 900 | 0.02 MB | 8.61s | Daily regional & category business aggregations |
| **End-to-End Total** | — | **2.23x reduction** | **49.55s** | **10,090 rows/sec** sustained throughput; `QualityReport.passed = True` |

## Repository Structure

```text
pyspark-medallion-etl-pipeline/
├── .github/workflows/ci.yml   # Automated Pytest CI with Java 17 + Python 3.11
├── src/
│   ├── __init__.py
│   ├── schemas.py             # Explicit PySpark StructType definitions
│   ├── quality.py             # Silver layer QualityReport validation gate
│   └── pipeline.py            # Bronze, Silver, and Gold Spark transformations
├── tests/
│   └── test_pipeline.py       # End-to-end Medallion integration & deduplication tests
├── .gitignore
└── requirements.txt


## Quickstart

```bash
pip install -r requirements.txt
pytest -v

