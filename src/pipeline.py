"""PySpark Medallion ETL Pipeline: Bronze -> Silver -> Gold."""

from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F
from src.schemas import RAW_ORDERS_SCHEMA


def create_spark_session(app_name: str = "PySparkMedallionETL") -> SparkSession:
    """Create or retrieve a local SparkSession with Parquet partition overwrite enabled."""
    return (
        SparkSession.builder.appName(app_name)
        .config("spark.sql.sources.partitionOverwriteMode", "dynamic")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )


def ingest_bronze(
    spark: SparkSession,
    raw_path: str,
    bronze_path: str,
    file_format: str = "csv",
) -> DataFrame:
    """Ingest raw retail orders with explicit schema enforcement into Bronze Parquet."""
    reader = spark.read.schema(RAW_ORDERS_SCHEMA)
    if file_format.lower() == "csv":
        raw_df = reader.option("header", True).option("mode", "DROPMALFORMED").csv(raw_path)
    elif file_format.lower() == "json":
        raw_df = reader.option("mode", "DROPMALFORMED").json(raw_path)
    else:
        raise ValueError(f"Unsupported input format: {file_format}")

    bronze_df = raw_df.withColumn("ingested_at", F.current_timestamp())
    bronze_df.write.mode("overwrite").parquet(bronze_path)
    return bronze_df


def transform_silver(bronze_df: DataFrame, silver_path: str) -> DataFrame:
    """Clean, standardize, and deduplicate orders by latest order_timestamp."""
    cleaned_df = (
        bronze_df.filter(
            F.col("order_id").isNotNull()
            & F.col("customer_id").isNotNull()
            & F.col("order_timestamp").isNotNull()
        )
        .withColumn("order_id", F.trim(F.col("order_id")))
        .withColumn("customer_id", F.trim(F.col("customer_id")))
        .withColumn("region", F.initcap(F.trim(F.coalesce(F.col("region"), F.lit("Unknown")))))
        .withColumn(
            "product_category",
            F.initcap(F.trim(F.coalesce(F.col("product_category"), F.lit("Uncategorized")))),
        )
        .withColumn("quantity", F.col("quantity").cast("int"))
        .withColumn("unit_price", F.round(F.col("unit_price").cast("double"), 2))
        .filter((F.col("quantity") > 0) & (F.col("unit_price") >= 0.0))
        .withColumn("gross_amount", F.round(F.col("quantity") * F.col("unit_price"), 2))
        .withColumn("order_date", F.to_date(F.col("order_timestamp")))
    )

    dedup_window = Window.partitionBy("order_id").orderBy(F.col("order_timestamp").desc())
    silver_df = (
        cleaned_df.withColumn("_row_num", F.row_number().over(dedup_window))
        .filter(F.col("_row_num") == 1)
        .drop("_row_num")
    )

    silver_df.write.mode("overwrite").partitionBy("order_date", "region").parquet(silver_path)
    return silver_df


def aggregate_gold(silver_df: DataFrame, gold_path: str) -> DataFrame:
    """Aggregate Silver orders into daily regional and category KPIs."""
    gold_df = (
        silver_df.groupBy("order_date", "region", "product_category")
        .agg(
            F.count("order_id").alias("total_orders"),
            F.countDistinct("customer_id").alias("unique_customers"),
            F.sum("quantity").alias("total_units"),
            F.round(F.sum("gross_amount"), 2).alias("net_revenue"),
            F.round(F.avg("gross_amount"), 2).alias("avg_order_value"),
        )
        .orderBy("order_date", "region", "product_category")
    )

    gold_df.write.mode("overwrite").partitionBy("order_date").parquet(gold_path)
    return gold_df


def run_pipeline(
    raw_path: str,
    warehouse_base_path: str,
    file_format: str = "csv",
) -> dict[str, int]:
    """Execute full Bronze -> Silver -> Gold Medallion ETL flow and return row counts."""
    spark = create_spark_session()
    bronze_df = ingest_bronze(spark, raw_path, f"{warehouse_base_path}/bronze", file_format)
    silver_df = transform_silver(bronze_df, f"{warehouse_base_path}/silver")
    gold_df = aggregate_gold(silver_df, f"{warehouse_base_path}/gold")
    return {
        "bronze_rows": bronze_df.count(),
        "silver_rows": silver_df.count(),
        "gold_rows": gold_df.count(),
    }
