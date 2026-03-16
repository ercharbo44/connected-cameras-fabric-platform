# Databricks notebook source
# MAGIC %md
# MAGIC # 01 — Bronze Ingestion
# MAGIC
# MAGIC Loads raw CSV and Parquet files from the Lakehouse `Files/landing/` folder
# MAGIC into Bronze Delta tables. Data is stored immutably with ingestion metadata.
# MAGIC
# MAGIC **Prerequisites:**
# MAGIC - Upload `sample_data/` contents to `Files/landing/` in the Lakehouse
# MAGIC - Attach this notebook to the Lakehouse `lh_cameras_dev`

# COMMAND ----------

from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp, lit, input_file_name

spark = SparkSession.builder.getOrCreate()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

# Base path — adjust if your Lakehouse mount point differs.
# In Fabric, the default Lakehouse path is available via `abfss://`.
# When the notebook is attached to a Lakehouse, you can use relative paths.
LANDING_PATH = "Files/landing"
BRONZE_PATH = "Tables"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Ingest Reference Data (CSV → Bronze Delta)

# COMMAND ----------

def ingest_csv_to_bronze(entity_name: str):
    """Read a CSV file from landing and write as a Bronze Delta table."""
    src = f"{LANDING_PATH}/{entity_name}.csv"
    tgt = f"{BRONZE_PATH}/bronze_batch_{entity_name}"

    df = (
        spark.read
        .option("header", "true")
        .option("inferSchema", "true")
        .csv(src)
        .withColumn("__ingestion_ts", current_timestamp())
        .withColumn("__source_file", input_file_name())
    )

    df.write.format("delta").mode("overwrite").save(tgt)
    print(f"✓ bronze_batch_{entity_name}: {df.count()} rows")
    return df

# COMMAND ----------

df_customers = ingest_csv_to_bronze("customers")
df_sites = ingest_csv_to_bronze("sites")
df_cameras = ingest_csv_to_bronze("cameras")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Ingest Historical Events (Parquet → Bronze Delta)

# COMMAND ----------

events_src = f"{LANDING_PATH}/events/"

df_events = (
    spark.read
    .parquet(events_src)
    .withColumn("__ingestion_ts", current_timestamp())
    .withColumn("__source_file", input_file_name())
)

df_events.write.format("delta").mode("overwrite").save(
    f"{BRONZE_PATH}/bronze_batch_events"
)

print(f"✓ bronze_batch_events: {df_events.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Validation

# COMMAND ----------

for table_name in ["bronze_batch_customers", "bronze_batch_sites",
                    "bronze_batch_cameras", "bronze_batch_events"]:
    count = spark.read.format("delta").load(f"{BRONZE_PATH}/{table_name}").count()
    print(f"  {table_name}: {count:,} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC
# MAGIC | Table | Source | Format |
# MAGIC |-------|--------|--------|
# MAGIC | `bronze_batch_customers` | `customers.csv` | Delta |
# MAGIC | `bronze_batch_sites` | `sites.csv` | Delta |
# MAGIC | `bronze_batch_cameras` | `cameras.csv` | Delta |
# MAGIC | `bronze_batch_events` | `events/*.parquet` | Delta |
# MAGIC
# MAGIC All tables include `__ingestion_ts` and `__source_file` metadata columns.
# MAGIC
# MAGIC **Next:** Run `02_silver_transform.py` to clean and normalize.
