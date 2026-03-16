# ──────────────────────────────────────────────────────────────
# Bronze Ingestion — Generic Notebook Template
# ──────────────────────────────────────────────────────────────
# This notebook reads raw data from a source and writes it
# to the Bronze layer in Delta format, partitioned by
# ingestion date.
#
# Parameters (set via Fabric Pipeline):
#   - source_name: logical name of the source system
#   - source_path: path or connection string to the source
#   - bronze_path: OneLake path to the Bronze layer
# ──────────────────────────────────────────────────────────────

# COMMAND ----------

# Parameters — injected by Fabric Pipeline
source_name = ""   # e.g., "erp_orders"
source_path = ""   # e.g., "abfss://..."
bronze_path = ""   # e.g., "Tables/bronze"

# COMMAND ----------

from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp, lit
from datetime import date

spark = SparkSession.builder.getOrCreate()

# COMMAND ----------

# TODO: Implement source-specific read logic
# df_raw = spark.read.format("parquet").load(source_path)
#
# df_enriched = (
#     df_raw
#     .withColumn("__ingestion_ts", current_timestamp())
#     .withColumn("__source", lit(source_name))
#     .withColumn("__ingestion_date", lit(str(date.today())))
# )
#
# df_enriched.write \
#     .format("delta") \
#     .mode("append") \
#     .partitionBy("__ingestion_date") \
#     .save(f"{bronze_path}/{source_name}")

print(f"Placeholder — Bronze ingestion for '{source_name}' not yet implemented.")
