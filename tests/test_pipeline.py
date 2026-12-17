"""Unit tests for the PySpark Medallion ETL pipeline and quality checks."""

from datetime import datetime
import pytest
from pyspark.sql import SparkSession
from src.pipeline import aggregate_gold, create_spark_session, transform_silver
from src.quality import validate_gold, validate_silver
from src.schemas import RAW_ORDERS_SCHEMA


@pytest.fixture(scope="module")
def spark() -> SparkSession:
    session = create_spark_session("PySparkMedallionETLTests")
    yield session
    session.stop()


def test_transform_silver_deduplicates_and_cleans(spark: SparkSession, tmp_path) -> None:
    rows = [
        (" O1 ", " C1 ", "electronics", 1, 100.0, datetime(2026, 12, 10, 10, 0, 0), " south "),
        ("O1", "C1", "ELECTRONICS", 2, 100.0, datetime(2026, 12, 10, 12, 0, 0), "south"),
        ("O2", "C2", None, 3, 20.0, datetime(2026, 12, 10, 14, 0, 0), None),
        ("O3", "C3", "books", 0, 50.0, datetime(2026, 12, 10, 15, 0, 0), "north"),
    ]
    bronze_df = spark.createDataFrame(rows, schema=RAW_ORDERS_SCHEMA)
    silver_df = transform_silver(bronze_df, str(tmp_path / "silver"))

    result = {row["order_id"]: row.asDict() for row in silver_df.collect()}
    assert len(result) == 2
    assert result["O1"]["quantity"] == 2
    assert result["O1"]["gross_amount"] == 200.0
    assert result["O1"]["region"] == "South"
    assert result["O1"]["product_category"] == "Electronics"
    assert result["O2"]["region"] == "Unknown"
    assert result["O2"]["product_category"] == "Uncategorized"

    quality = validate_silver(silver_df)
    assert quality["duplicate_orders"] == 0
    assert quality["null_keys"] == 0


def test_aggregate_gold_computes_kpis(spark: SparkSession, tmp_path) -> None:
    rows = [
        ("O1", "C1", "electronics", 2, 100.0, datetime(2026, 12, 10, 10, 0, 0), "south"),
        ("O2", "C2", "electronics", 1, 50.0, datetime(2026, 12, 10, 11, 0, 0), "south"),
    ]
    bronze_df = spark.createDataFrame(rows, schema=RAW_ORDERS_SCHEMA)
    silver_df = transform_silver(bronze_df, str(tmp_path / "silver_gold"))
    gold_df = aggregate_gold(silver_df, str(tmp_path / "gold"))

    records = gold_df.collect()
    assert len(records) == 1
    row = records[0].asDict()
    assert row["total_orders"] == 2
    assert row["unique_customers"] == 2
    assert row["total_units"] == 3
    assert row["net_revenue"] == 250.0
    assert row["avg_order_value"] == 125.0

    quality = validate_gold(gold_df)
    assert quality["invalid_kpis"] == 0


def test_validate_silver_detects_duplicates(spark: SparkSession) -> None:
    rows = [
        ("O1", "C1", "books", 1, 10.0, datetime(2026, 12, 10, 10, 0, 0), "north"),
        ("O1", "C1", "books", 1, 10.0, datetime(2026, 12, 10, 10, 0, 0), "north"),
    ]
    dup_df = spark.createDataFrame(rows, schema=RAW_ORDERS_SCHEMA)
    with pytest.raises(ValueError, match="duplicate order_id"):
        validate_silver(dup_df)
