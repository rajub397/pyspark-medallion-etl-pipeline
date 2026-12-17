"""Automated data quality checks for Silver and Gold Medallion layers."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def validate_silver(silver_df: DataFrame) -> dict[str, int]:
    """Validate Silver layer invariants and raise ValueError on any violation."""
    total_rows = silver_df.count()
    if total_rows == 0:
        raise ValueError("Silver quality check failed: DataFrame is empty.")

    null_keys = silver_df.filter(
        F.col("order_id").isNull()
        | F.col("customer_id").isNull()
        | F.col("order_timestamp").isNull()
    ).count()
    if null_keys > 0:
        raise ValueError(f"Silver quality check failed: {null_keys} rows have null key fields.")

    duplicate_orders = (
        silver_df.groupBy("order_id").count().filter(F.col("count") > 1).count()
    )
    if duplicate_orders > 0:
        raise ValueError(
            f"Silver quality check failed: {duplicate_orders} duplicate order_id values found."
        )

    invalid_amounts = silver_df.filter(
        (F.col("quantity") <= 0) | (F.col("unit_price") < 0.0) | (F.col("gross_amount") < 0.0)
    ).count()
    if invalid_amounts > 0:
        raise ValueError(
            f"Silver quality check failed: {invalid_amounts} rows have invalid quantity/price."
        )

    return {
        "total_rows": total_rows,
        "null_keys": null_keys,
        "duplicate_orders": duplicate_orders,
        "invalid_amounts": invalid_amounts,
    }


def validate_gold(gold_df: DataFrame) -> dict[str, int]:
    """Validate Gold layer KPI aggregates and raise ValueError on any violation."""
    total_rows = gold_df.count()
    if total_rows == 0:
        raise ValueError("Gold quality check failed: DataFrame is empty.")

    invalid_kpis = gold_df.filter(
        (F.col("total_orders") <= 0)
        | (F.col("unique_customers") <= 0)
        | (F.col("total_units") <= 0)
        | (F.col("net_revenue") < 0.0)
        | (F.col("avg_order_value") < 0.0)
    ).count()
    if invalid_kpis > 0:
        raise ValueError(
            f"Gold quality check failed: {invalid_kpis} rows contain invalid KPI metrics."
        )

    return {
        "total_rows": total_rows,
        "invalid_kpis": invalid_kpis,
    }
