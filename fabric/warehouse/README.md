# Warehouse — Connected Cameras

## Fabric Item

| Property | Value |
|----------|-------|
| Name | `wh_cameras_{env}` |
| Type | Warehouse |
| Schemas | `dbo` (star schema), `staging`, `security` |

## How to Create

1. Open the target Fabric workspace (e.g., `cameras-dev`)
2. Click **+ New** → **Warehouse**
3. Name it `wh_cameras_dev` (adapt suffix per environment)
4. Run the SQL scripts in `src/sql/` in order (see below)

## SQL Script Execution Order

| # | Script | Purpose |
|---|--------|---------|
| 1 | `01_create_schemas.sql` | Create `staging` and `security` schemas |
| 2 | `02_create_dimensions.sql` | Create `dim_camera`, `dim_site`, `dim_customer`, `dim_event_type` |
| 3 | `03_create_facts.sql` | Create `fact_camera_events_daily`, `fact_alerts` |
| 4 | `04_load_dimensions.sql` | Load dimensions from Lakehouse Gold (via cross-database query) |
| 5 | `05_load_facts.sql` | Load facts from Lakehouse Gold |
| 6 | `06_create_rls.sql` | Create RLS security predicates (optional) |

## Why Warehouse + Lakehouse?

See [ADR-102](../../docs/adr/ADR-102-warehouse-for-bi-serving.md):
- Warehouse provides T-SQL DML (INSERT, MERGE, UPDATE) for incremental loads
- Column-level security (CLS) and RLS with security predicates
- Familiar SQL interface for BI teams
- Lakehouse SQL Analytics Endpoint is read-only — insufficient for star schema management
