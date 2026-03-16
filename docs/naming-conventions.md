# Naming Conventions

Consistent naming across all Fabric artifacts, code, and documentation.

---

## General Rules

1. **lowercase_snake_case** for all technical names (tables, columns, files)
2. **PascalCase** for KQL tables and columns (KQL convention)
3. **kebab-case** for file and folder names
4. **UPPER_CASE** for environment variables and constants

---

## Fabric Workspaces

Pattern: `{domain}-{environment}`

| Example | Description |
|---------|-------------|
| `cameras-dev` | Connected cameras domain — development |
| `cameras-test` | Connected cameras domain — testing |
| `cameras-prod` | Connected cameras domain — production |

---

## Lakehouse

### Lakehouse name
`lh_cameras_{env}` (e.g., `lh_cameras_dev`)

### Table names (Delta)

| Layer | Pattern | Example |
|-------|---------|---------|
| Bronze | `bronze_{source}_{entity}` | `bronze_batch_cameras`, `bronze_batch_events` |
| Silver | `silver_{entity}` | `silver_camera_events`, `silver_cameras` |
| Gold | `gold_{entity}` | `gold_camera_events_daily`, `gold_cameras` |

### Column names
- `snake_case`
- Timestamps: `{name}_ts` or `timestamp`
- Dates: `{name}_date`
- Booleans: `is_{adjective}` (e.g., `is_active`)
- Metadata columns: `__` prefix (e.g., `__ingestion_ts`, `__source_file`)

---

## Warehouse

### Warehouse name
`wh_cameras_{env}` (e.g., `wh_cameras_dev`)

### Schema names

| Schema | Purpose |
|--------|---------|
| `dbo` | Star schema tables (dims + facts) |
| `staging` | Staging/load tables |
| `security` | RLS functions and policies |

### Table names

| Type | Pattern | Example |
|------|---------|---------|
| Dimension | `dim_{entity}` | `dim_camera`, `dim_site` |
| Fact | `fact_{entity}_{grain}` | `fact_camera_events_daily` |
| Staging | `stg_{entity}` | `stg_camera_events` |

---

## RTI (Real-Time Intelligence)

### Eventhouse name
`eh_cameras_{env}`

### KQL Database name
`kqldb_cameras_{env}`

### KQL Table names
- **PascalCase** (KQL convention)
- `CameraEvents`, `Alerts`

### KQL Function names
- **PascalCase** with descriptive prefix
- `EventsPerMinuteBySite()`, `TopCamerasByCriticalEvents()`

---

## Files & Folders

| Type | Convention | Example |
|------|-----------|---------|
| Spark notebooks | `snake_case.py` | `01_bronze_ingest.py` |
| SQL scripts | `snake_case.sql` | `01_create_dimensions.sql` |
| KQL scripts | `PascalCase.kql` | `DatabaseSchema.kql` |
| Documentation | `kebab-case.md` or `UPPER_CASE.md` | `data-contract.md`, `README.md` |
| Config files | `lowercase.{ext}` | `dev.yaml`, `prod.tfvars` |

---

## Identifiers

| Entity | Format | Example |
|--------|--------|---------|
| Camera ID | `CAM-{5 digits}` | `CAM-00142` |
| Site ID | `SITE-{4 digits}` | `SITE-0023` |
| Customer ID | `CUST-{3 digits}` | `CUST-007` |
| Event ID | `evt-{UUID v4}` | `evt-a1b2c3d4-...` |
| Alert ID | `alt-{UUID v4}` | `alt-b2c3d4e5-...` |
