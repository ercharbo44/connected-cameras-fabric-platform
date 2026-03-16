# Quickstart — End-to-End Demo Deployment

This guide walks you through deploying the entire Connected Cameras data platform in Microsoft Fabric, from scratch, using the artifacts in this repository.

**Time estimate**: ~45 minutes for a first-time setup.

---

## Prerequisites

| Requirement | Details |
|-------------|---------|
| Microsoft Fabric capacity | F2 minimum (trial works) |
| Fabric workspace | One workspace with Contributor access |
| Python 3.10+ | For running the data generator locally |
| Azure Event Hub (optional) | Only needed for RTI streaming demo; can use Eventstream Custom App instead |

---

## Step 0: Generate Sample Data

Run the synthetic data generator locally to produce demo files.

```bash
cd FabricRoadshow

# Install pyarrow for Parquet support (optional but recommended)
pip install pyarrow

# Generate 30 days of batch data
python src/data_generator/generate_batch.py \
  --output-dir ./sample_data \
  --days 30 \
  --events-per-day 5000 \
  --seed 42
```

This creates:
- `sample_data/customers.csv` (5 customers)
- `sample_data/sites.csv` (~16 sites)
- `sample_data/cameras.csv` (~92 cameras)
- `sample_data/events/events_YYYY-MM-DD.parquet` (30 files, ~150K events total)

---

## Step 1: Create Fabric Items

Open your Fabric workspace and create the following items:

### 1.1 Lakehouse

1. **+ New** → **Lakehouse** → Name: `lh_cameras_dev`
2. In the Lakehouse explorer, create a folder: `Files/landing/`
3. Upload the sample data:
   - Upload `customers.csv`, `sites.csv`, `cameras.csv` to `Files/landing/`
   - Upload the entire `events/` folder to `Files/landing/events/`

### 1.2 Warehouse

1. **+ New** → **Warehouse** → Name: `wh_cameras_dev`
2. (SQL scripts will be run in Step 4)

### 1.3 Eventhouse + KQL Database

1. **+ New** → **Eventhouse** → Name: `eh_cameras_dev`
2. A KQL Database is auto-created — rename it to `kqldb_cameras_dev`

### 1.4 Eventstream

1. **+ New** → **Eventstream** → Name: `es_cameras_dev`
2. (Configuration in Step 5)

---

## Step 2: Run Bronze Ingestion

1. In the workspace, **+ New** → **Notebook**
2. **Attach** the notebook to `lh_cameras_dev` (click the Lakehouse icon in the left panel → add existing Lakehouse)
3. Copy the content of `src/notebooks/01_bronze_ingest.py` into the notebook
4. **Run All**
5. Verify in the Lakehouse explorer:
   - `Tables/bronze_batch_customers` ✓
   - `Tables/bronze_batch_sites` ✓
   - `Tables/bronze_batch_cameras` ✓
   - `Tables/bronze_batch_events` ✓

---

## Step 3: Run Silver + Gold Transformations

### Silver

1. Create a new notebook, attach to `lh_cameras_dev`
2. Paste content of `src/notebooks/02_silver_transform.py`
3. **Run All**
4. Verify Silver tables appear in the Lakehouse explorer

### Gold

1. Create a new notebook, attach to `lh_cameras_dev`
2. Paste content of `src/notebooks/03_gold_curate.py`
3. **Run All**
4. Verify Gold tables:
   - `Tables/gold_customers` ✓
   - `Tables/gold_sites` ✓
   - `Tables/gold_cameras` ✓
   - `Tables/gold_camera_events_daily` ✓

---

## Step 4: Set Up Warehouse Star Schema

1. Open `wh_cameras_dev` in the Fabric workspace
2. Click **New SQL query** and run each script in order:

| # | Script | Action |
|---|--------|--------|
| 1 | `src/sql/01_create_schemas.sql` | Creates `staging` and `security` schemas |
| 2 | `src/sql/02_create_dimensions.sql` | Creates dim tables + seeds `dim_event_type` |
| 3 | `src/sql/03_create_facts.sql` | Creates `fact_camera_events_daily` and `fact_alerts` |
| 4 | `src/sql/04_load_dimensions.sql` | Loads dims from Lakehouse Gold (cross-DB query) |
| 5 | `src/sql/05_load_facts.sql` | Loads facts with surrogate key lookups |

> **Important**: In scripts 04 and 05, replace `lh_cameras_dev` with your actual Lakehouse name if different.

3. Validate:
```sql
SELECT 'dim_customer' AS tbl, COUNT(*) AS cnt FROM dbo.dim_customer
UNION ALL
SELECT 'dim_site', COUNT(*) FROM dbo.dim_site
UNION ALL
SELECT 'dim_camera', COUNT(*) FROM dbo.dim_camera
UNION ALL
SELECT 'dim_event_type', COUNT(*) FROM dbo.dim_event_type
UNION ALL
SELECT 'fact_events_daily', COUNT(*) FROM dbo.fact_camera_events_daily;
```

---

## Step 5: Set Up Real-Time Intelligence

### 5.1 KQL Database Schema

1. Open `kqldb_cameras_dev` in the workspace
2. Click **Explore your data** (opens KQL editor)
3. Paste the content of `src/kql/DatabaseSchema.kql`
4. Run the script (tables, mappings, and functions are created)

### 5.2 Eventstream Configuration

1. Open `es_cameras_dev`
2. **Add Source**:
   - **Option A — Custom App** (easiest for demo): Select "Custom App". Copy the connection string.
   - **Option B — Event Hub**: Enter your Event Hub namespace, name, and SAS key.
3. **Add Destination**: Select **KQL Database** → `kqldb_cameras_dev` → table `CameraEvents` → mapping `CameraEventsMapping`
4. **Activate** the Eventstream

### 5.3 Stream Events

Run the streaming simulator locally:

```bash
# Option A: If using Custom App, pipe to the Eventstream endpoint
python src/data_generator/generate_stream.py \
  --events-per-second 10 \
  --duration-seconds 300

# The events print to stdout as JSON lines.
# To send to Event Hub, use the Azure Event Hub SDK or az CLI.
# For Custom App, use the connection string with the Azure Event Hub SDK:
#   pip install azure-eventhub
#   Then use EventHubProducerClient to send events.
```

### 5.4 KQL Queryset

1. **+ New** → **KQL Queryset** → Name: `qs_cameras_dev`
2. Connect to `kqldb_cameras_dev`
3. Paste queries from `src/kql/SavedQueries.kql`
4. Run a few queries to verify data is flowing

### 5.5 Real-Time Dashboard

1. **+ New** → **Real-Time Dashboard** → Name: `rtd_cameras_dev`
2. Add data source: `kqldb_cameras_dev`
3. Create tiles following the specification in `src/kql/DashboardSpec.md`
4. Set auto-refresh to 30 seconds

### 5.6 Activator (Optional)

1. From a dashboard tile, click **Set alert** to create Activator rules
2. Follow the rules defined in `src/kql/ActivatorRules.md`

---

## Step 6: Verify End-to-End

### Batch Path Validation

| Check | Expected |
|-------|----------|
| Lakehouse Bronze tables exist (4 tables) | ✓ |
| Lakehouse Silver tables exist (4 tables) | ✓ |
| Lakehouse Gold tables exist (4 tables) | ✓ |
| Warehouse dims populated | ✓ (check row counts) |
| Warehouse fact populated | ✓ (30 days of daily aggregates) |

### Real-Time Path Validation

| Check | Expected |
|-------|----------|
| Eventstream status: Running | ✓ |
| KQL: `CameraEvents \| count` returns > 0 | ✓ |
| Dashboard tiles are populated | ✓ |
| `OfflineCameras(5)` returns results during simulation | ✓ |

### Quick KQL Smoke Test

```kql
// Should return recent events
CameraEvents
| where Timestamp > ago(5m)
| take 10

// Should return event counts
EventsPerMinuteBySite(5)
```

---

## Optional: DirectLake Semantic Model

1. In the workspace, click on `lh_cameras_dev` → **New semantic model**
2. Select Gold tables: `gold_customers`, `gold_sites`, `gold_cameras`, `gold_camera_events_daily`
3. The model is auto-created in DirectLake mode
4. Open in the web modeler → define relationships:
   - `gold_camera_events_daily.camera_id` → `gold_cameras.camera_id`
   - `gold_camera_events_daily.site_id` → `gold_sites.site_id`
   - `gold_camera_events_daily.customer_id` → `gold_customers.customer_id`
5. Create a Power BI report on top

---

## Cleanup

To remove demo artifacts:
1. Delete the Fabric items from the workspace (Lakehouse, Warehouse, Eventhouse, Eventstream, etc.)
2. Or delete the entire workspace
3. Delete `sample_data/` from local disk: `rm -rf sample_data/`

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Bronze notebook fails: "path not found" | Ensure files are uploaded to `Files/landing/` in the Lakehouse |
| Cross-database query fails in Warehouse | Ensure both Lakehouse and Warehouse are in the same workspace |
| Eventstream not receiving events | Check source connection string; check Eventstream status in Monitoring Hub |
| KQL queries return 0 rows | Wait 30–60 sec for ingestion; check `.show ingestion failures` |
| Dashboard tiles show "No data" | Verify KQL Database has data; check `CameraEvents \| count` |

---

## What's Next?

- [ ] Set up Git integration for the workspace
- [ ] Configure Fabric Deployment Pipelines (dev → test → prod)
- [ ] Provision Terraform infrastructure (`infra/terraform/`)
- [ ] Add dbt models (`transform/dbt/`) for SQL-first transforms
- [ ] Configure RLS (`src/sql/06_create_rls.sql`)
- [ ] Set up Activator alerts for production monitoring
- [ ] Build Power BI reports on the DirectLake semantic model
