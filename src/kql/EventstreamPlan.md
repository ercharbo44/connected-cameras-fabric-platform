# Eventstream Transformation Plan

## Eventstream: `es_cameras_{env}`

### Source

| Property | Value |
|----------|-------|
| Type | Event Hub / Custom App |
| Format | JSON |
| Serialization | UTF-8, JSON Lines |

### Incoming Event Schema

From the camera event simulator (`generate_stream.py`):

```json
{
  "event_id": "evt-...",
  "camera_id": "CAM-00142",
  "site_id": "SITE-0023",
  "customer_id": "CUST-007",
  "event_type": "PersonDetected",
  "severity": "Medium",
  "timestamp": "2026-03-16T14:32:07.123Z",
  "confidence": 0.92,
  "metadata": "{...}"
}
```

### Transformations (In-Stream)

Eventstream supports inline transformations before routing to the destination. Apply the following:

| # | Operation | Description |
|---|-----------|-------------|
| 1 | **Rename fields** | Map `snake_case` source fields to `PascalCase` KQL columns: `event_id` → `EventId`, `camera_id` → `CameraId`, etc. |
| 2 | **Parse metadata** | Convert `metadata` string to dynamic (JSON) type |
| 3 | **Add IngestionTime** | Add system timestamp `IngestionTime = now()` |
| 4 | **Filter nulls** | Drop events where `event_id` or `camera_id` is null |

### Eventstream transformation (pseudo-SQL in Fabric UI)

```sql
SELECT
    event_id        AS EventId,
    camera_id       AS CameraId,
    site_id         AS SiteId,
    customer_id     AS CustomerId,
    event_type      AS EventType,
    severity        AS Severity,
    timestamp       AS [Timestamp],
    confidence      AS Confidence,
    TRY_PARSE_JSON(metadata) AS Metadata,
    SYSTEM.Timestamp() AS IngestionTime
FROM EventstreamInput
WHERE event_id IS NOT NULL
  AND camera_id IS NOT NULL
```

### Destination

| Property | Value |
|----------|-------|
| Type | KQL Database |
| Database | `kqldb_cameras_{env}` |
| Table | `CameraEvents` |
| Mapping | `CameraEventsMapping` (defined in DatabaseSchema.kql) |
| Format | JSON |

### Routing (Optional Multi-Destination)

| Destination | Condition | Purpose |
|-------------|-----------|---------|
| KQL Database → `CameraEvents` | All events | Primary analytical store |
| KQL Database → `Alerts` | `Severity IN ('High', 'Critical')` | Pre-filtered alert store |
| Lakehouse → `Files/stream_landing/` | All events (optional) | Batch convergence backup |

### Diagram

```
Event Hub / Custom App
        │
        ▼
   Eventstream (es_cameras_{env})
        │
        ├── Transform: Rename + Parse + Filter
        │
        ├──► KQL Database: CameraEvents (all events)
        │
        ├──► KQL Database: Alerts (severity filter)
        │
        └──► Lakehouse: Files/stream_landing/ (optional)
```

### Configuration Steps in Fabric UI

1. Open the workspace → **+ New** → **Eventstream** → name: `es_cameras_{env}`
2. **Add Source**: Choose **Event Hub** (or **Custom App** for demo)
   - For Custom App: use the provided connection string to send events from `generate_stream.py`
   - For Event Hub: provide the Event Hub namespace, name, and SAS key
3. **Add Transformation** (optional): Click **Transform events** → write the SQL above
4. **Add Destination**: Select **KQL Database** → `kqldb_cameras_{env}` → table `CameraEvents` → mapping `CameraEventsMapping`
5. **Activate** the Eventstream
6. **Validate**: Check the Eventstream monitoring view for event throughput
