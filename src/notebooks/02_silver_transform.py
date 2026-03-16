# Databricks notebook source
# MAGIC %md
# MAGIC # 02 — Silver Transformation
# MAGIC
# MAGIC Reads Bronze tables, applies:
# MAGIC - Schema enforcement (explicit casts and renames)
# MAGIC - Deduplication on primary keys
# MAGIC - Data quality filters (nulls, invalid values)
# MAGIC
# MAGIC Writes cleaned data to Silver Delta tables.

# COMMAND ----------

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, trim, upper, to_date, to_timestamp,
    current_timestamp, row_number, when
)
from pyspark.sql.window import Window

spark = SparkSession.builder.getOrCreate()

# COMMAND ----------

BRONZE_PATH = "Tables"
SILVER_PATH = "Tables"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Silver Customers

# COMMAND ----------

df_customers_bronze = spark.read.format("delta").load(
    f"{BRONZE_PATH}/bronze_batch_customers"
)

df_customers_silver = (
    df_customers_bronze
    .select(
        trim(col("customer_id")).alias("customer_id"),
        trim(col("customer_name")).alias("customer_name"),
        trim(col("industry")).alias("industry"),
        trim(col("tier")).alias("tier"),
        upper(trim(col("country"))).alias("country"),
        to_date(col("created_date")).alias("created_date"),
    )
    .filter(col("customer_id").isNotNull())
    .dropDuplicates(["customer_id"])
    .withColumn("__processed_ts", current_timestamp())
)

df_customers_silver.write.format("delta").mode("overwrite").save(
    f"{SILVER_PATH}/silver_customers"
)
print(f"✓ silver_customers: {df_customers_silver.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Silver Sites

# COMMAND ----------

df_sites_bronze = spark.read.format("delta").load(
    f"{BRONZE_PATH}/bronze_batch_sites"
)

df_sites_silver = (
    df_sites_bronze
    .select(
        trim(col("site_id")).alias("site_id"),
        trim(col("site_name")).alias("site_name"),
        trim(col("address")).alias("address"),
        trim(col("city")).alias("city"),
        upper(trim(col("country"))).alias("country"),
        trim(col("timezone")).alias("timezone"),
        trim(col("customer_id")).alias("customer_id"),
    )
    .filter(col("site_id").isNotNull())
    .dropDuplicates(["site_id"])
    .withColumn("__processed_ts", current_timestamp())
)

df_sites_silver.write.format("delta").mode("overwrite").save(
    f"{SILVER_PATH}/silver_sites"
)
print(f"✓ silver_sites: {df_sites_silver.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Silver Cameras

# COMMAND ----------

df_cameras_bronze = spark.read.format("delta").load(
    f"{BRONZE_PATH}/bronze_batch_cameras"
)

df_cameras_silver = (
    df_cameras_bronze
    .select(
        trim(col("camera_id")).alias("camera_id"),
        trim(col("camera_model")).alias("camera_model"),
        trim(col("firmware_version")).alias("firmware_version"),
        to_date(col("install_date")).alias("install_date"),
        trim(col("site_id")).alias("site_id"),
        trim(col("customer_id")).alias("customer_id"),
        when(upper(trim(col("is_active"))) == "TRUE", True)
        .otherwise(False)
        .alias("is_active"),
    )
    .filter(col("camera_id").isNotNull())
    .dropDuplicates(["camera_id"])
    .withColumn("__processed_ts", current_timestamp())
)

df_cameras_silver.write.format("delta").mode("overwrite").save(
    f"{SILVER_PATH}/silver_cameras"
)
print(f"✓ silver_cameras: {df_cameras_silver.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Silver Camera Events

# COMMAND ----------

df_events_bronze = spark.read.format("delta").load(
    f"{BRONZE_PATH}/bronze_batch_events"
)

# Deduplicate on event_id (keep latest by __ingestion_ts)
window_dedup = Window.partitionBy("event_id").orderBy(col("__ingestion_ts").desc())

df_events_silver = (
    df_events_bronze
    .withColumn("_rn", row_number().over(window_dedup))
    .filter(col("_rn") == 1)
    .drop("_rn")
    .select(
        trim(col("event_id")).alias("event_id"),
        trim(col("camera_id")).alias("camera_id"),
        trim(col("site_id")).alias("site_id"),
        trim(col("customer_id")).alias("customer_id"),
        trim(col("event_type")).alias("event_type"),
        trim(col("severity")).alias("severity"),
        to_timestamp(col("timestamp")).alias("event_timestamp"),
        col("confidence").cast("double").alias("confidence"),
        col("metadata").cast("string").alias("metadata"),
    )
    .filter(col("event_id").isNotNull())
    .filter(col("event_type").isin(
        "MotionDetected", "PersonDetected", "TamperDetected",
        "LowBattery", "Offline", "FirmwareUpdated"
    ))
    .withColumn("event_date", to_date(col("event_timestamp")))
    .withColumn("__processed_ts", current_timestamp())
)

df_events_silver.write.format("delta").mode("overwrite").save(
    f"{SILVER_PATH}/silver_camera_events"
)
print(f"✓ silver_camera_events: {df_events_silver.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Validation

# COMMAND ----------

for table_name in ["silver_customers", "silver_sites",
                    "silver_cameras", "silver_camera_events"]:
    df = spark.read.format("delta").load(f"{SILVER_PATH}/{table_name}")
    print(f"  {table_name}: {df.count():,} rows, {len(df.columns)} columns")

# COMMAND ----------

# MAGIC %md
# MAGIC **Next:** Run `03_gold_curate.py` to build analytical Gold tables.
