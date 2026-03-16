# Lakehouse — Connected Cameras

## Fabric Item

| Property | Value |
|----------|-------|
| Name | `lh_cameras_{env}` |
| Type | Lakehouse |
| Default storage format | Delta Lake |

## How to Create

1. Open the target Fabric workspace (e.g., `cameras-dev`)
2. Click **+ New** → **Lakehouse**
3. Name it `lh_cameras_dev` (adapt suffix per environment)
4. The Lakehouse will appear with empty `Tables/` and `Files/` folders

## Table Inventory

These Delta tables are created by Spark notebooks (not directly in Git):

| Layer | Table | Created By | Notebook |
|-------|-------|-----------|----------|
| Bronze | `bronze_batch_cameras` | `01_bronze_ingest.py` | Batch ingest |
| Bronze | `bronze_batch_sites` | `01_bronze_ingest.py` | Batch ingest |
| Bronze | `bronze_batch_customers` | `01_bronze_ingest.py` | Batch ingest |
| Bronze | `bronze_batch_events` | `01_bronze_ingest.py` | Batch ingest |
| Silver | `silver_cameras` | `02_silver_transform.py` | Clean & normalize |
| Silver | `silver_sites` | `02_silver_transform.py` | Clean & normalize |
| Silver | `silver_customers` | `02_silver_transform.py` | Clean & normalize |
| Silver | `silver_camera_events` | `02_silver_transform.py` | Clean & normalize |
| Gold | `gold_cameras` | `03_gold_curate.py` | Business-ready dims |
| Gold | `gold_sites` | `03_gold_curate.py` | Business-ready dims |
| Gold | `gold_customers` | `03_gold_curate.py` | Business-ready dims |
| Gold | `gold_camera_events_daily` | `03_gold_curate.py` | Daily aggregates |

## Files Folder

The `Files/` folder is used for:
- Landing zone for batch CSV/Parquet uploads (`Files/landing/`)
- Temporary staging files

## Direct Lake Note

Gold tables (`gold_*`) are optimized for DirectLake semantic models:
- Flat/star schema structure
- Minimal column count per table
- V-Order optimization applied by Fabric automatically
- No complex nested types (JSON columns flattened in Silver→Gold)
