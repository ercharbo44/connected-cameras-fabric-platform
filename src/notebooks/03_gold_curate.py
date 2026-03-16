# Databricks notebook source
# MAGIC %md
# MAGIC # 03 — Gold Curation
# MAGIC
# MAGIC Builds business-ready Gold tables from Silver:
# MAGIC - `gold_customers` — customer dimension
# MAGIC - `gold_sites` — site dimension
# MAGIC - `gold_cameras` — camera dimension
# MAGIC - `gold_camera_events_daily` — daily aggregated fact table
# MAGIC
# MAGIC These tables are optimized for DirectLake semantic models and
# MAGIC Warehouse loading.

# COMMAND ----------

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, count, avg, min as spark_min, max as spark_max,
    date_format, current_timestamp
)

spark = SparkSession.builder.getOrCreate()

# COMMAND ----------

SILVER_PATH = "Tables"
GOLD_PATH = "Tables"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Gold Customers

# COMMAND ----------

df_gold_customers = (
    spark.read.format("delta").load(f"{SILVER_PATH}/silver_customers")
    .select(
        "customer_id",
        "customer_name",
        "industry",
        "tier",
        "country",
        "created_date",
    )
)

df_gold_customers.write.format("delta").mode("overwrite").save(
    f"{GOLD_PATH}/gold_customers"
)
print(f"✓ gold_customers: {df_gold_customers.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Gold Sites

# COMMAND ----------

df_gold_sites = (
    spark.read.format("delta").load(f"{SILVER_PATH}/silver_sites")
    .select(
        "site_id",
        "site_name",
        "city",
        "country",
        "timezone",
        "customer_id",
    )
)

df_gold_sites.write.format("delta").mode("overwrite").save(
    f"{GOLD_PATH}/gold_sites"
)
print(f"✓ gold_sites: {df_gold_sites.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Gold Cameras

# COMMAND ----------

df_gold_cameras = (
    spark.read.format("delta").load(f"{SILVER_PATH}/silver_cameras")
    .select(
        "camera_id",
        "camera_model",
        "firmware_version",
        "install_date",
        "site_id",
        "customer_id",
        "is_active",
    )
)

df_gold_cameras.write.format("delta").mode("overwrite").save(
    f"{GOLD_PATH}/gold_cameras"
)
print(f"✓ gold_cameras: {df_gold_cameras.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Gold Camera Events — Daily Aggregates

# COMMAND ----------

df_events = spark.read.format("delta").load(
    f"{SILVER_PATH}/silver_camera_events"
)

df_gold_events_daily = (
    df_events
    .groupBy(
        "event_date",
        "camera_id",
        "site_id",
        "customer_id",
        "event_type",
        "severity",
    )
    .agg(
        count("*").alias("event_count"),
        avg("confidence").alias("avg_confidence"),
        spark_min("confidence").alias("min_confidence"),
        spark_max("confidence").alias("max_confidence"),
    )
    .withColumn("date_key",
                date_format(col("event_date"), "yyyyMMdd").cast("int"))
    .withColumn("__processed_ts", current_timestamp())
)

df_gold_events_daily.write.format("delta").mode("overwrite").save(
    f"{GOLD_PATH}/gold_camera_events_daily"
)
print(f"✓ gold_camera_events_daily: {df_gold_events_daily.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Validation & Summary

# COMMAND ----------

for table_name in ["gold_customers", "gold_sites",
                    "gold_cameras", "gold_camera_events_daily"]:
    df = spark.read.format("delta").load(f"{GOLD_PATH}/{table_name}")
    print(f"  {table_name}: {df.count():,} rows, {len(df.columns)} columns")

# COMMAND ----------

# Display a sample of the daily aggregates
df_sample = (
    spark.read.format("delta")
    .load(f"{GOLD_PATH}/gold_camera_events_daily")
    .orderBy(col("date_key").desc())
    .limit(20)
)
df_sample.show(truncate=False)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC
# MAGIC | Gold Table | Grain | Key Columns |
# MAGIC |-----------|-------|-------------|
# MAGIC | `gold_customers` | 1 row per customer | `customer_id` |
# MAGIC | `gold_sites` | 1 row per site | `site_id` |
# MAGIC | `gold_cameras` | 1 row per camera | `camera_id` |
# MAGIC | `gold_camera_events_daily` | 1 row per camera × event_type × day | `date_key`, `camera_id`, `event_type` |
# MAGIC
# MAGIC **Next:** Load into Warehouse star schema (`src/sql/` scripts)
# MAGIC or create DirectLake semantic model pointing to these Gold tables.
