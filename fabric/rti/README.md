# Real-Time Intelligence (RTI) — Connected Cameras

## Fabric Items

| Item | Name | Purpose |
|------|------|---------|
| Eventhouse | `eh_cameras_{env}` | Hosts the KQL Database |
| KQL Database | `kqldb_cameras_{env}` | Stores camera events and alerts |
| Eventstream | `es_cameras_{env}` | Ingests from Event Hub, routes to KQL DB |
| KQL Queryset | `qs_cameras_{env}` | Saved investigation queries |
| Real-Time Dashboard | `rtd_cameras_{env}` | Operations monitoring |
| Activator (optional) | `act_cameras_{env}` | Automated alerting |

## How to Create

### 1. Eventhouse + KQL Database

1. In the workspace, click **+ New** → **Eventhouse**
2. Name it `eh_cameras_dev` — this auto-creates a KQL Database with the same name
3. Rename the KQL Database to `kqldb_cameras_dev`
4. Open the KQL Database and run `src/kql/DatabaseSchema.kql` to create tables and functions

### 2. Eventstream

1. Click **+ New** → **Eventstream**
2. Name it `es_cameras_dev`
3. Add source: **Event Hub** (or **Custom App** for testing with the simulator)
4. Add transformation: see `src/kql/EventstreamPlan.md` for field mapping
5. Add destination: **KQL Database** → `kqldb_cameras_dev` → table `CameraEvents`

### 3. KQL Queryset

1. Click **+ New** → **KQL Queryset**
2. Name it `qs_cameras_dev`
3. Connect to `kqldb_cameras_dev`
4. Paste and save queries from `src/kql/SavedQueries.kql`

### 4. Real-Time Dashboard

1. Click **+ New** → **Real-Time Dashboard**
2. Name it `rtd_cameras_dev`
3. Add data source: `kqldb_cameras_dev`
4. Create tiles per specification in `src/kql/DashboardSpec.md`

### 5. Activator (Optional)

1. From the Real-Time Dashboard, select a tile → **Set alert**
2. Or create standalone: **+ New** → **Activator**
3. Configure triggers per `src/kql/ActivatorRules.md`

## OneLake Availability

Enable **OneLake availability** on the KQL Database to expose ingested events as Delta tables in OneLake. This allows the batch Lakehouse path to read RTI data for daily rollups:

1. Open KQL Database settings
2. Enable **OneLake availability** for the `CameraEvents` table
3. The data appears as a shortcut-readable Delta table in OneLake

## Git Integration Note

| Item | Git-Supported | Workaround |
|------|:------------:|------------|
| KQL Database schema | ✅ (via `.kql` scripts) | Run scripts post-deployment |
| KQL Queryset | ✅ | Fabric Git integration |
| Real-Time Dashboard | ⚠️ Partial | Export JSON + re-import, or manual setup per spec |
| Eventstream | ⚠️ Partial | Document config; recreate via UI or REST API |
| Activator | ❌ | Document rules; recreate via UI |
