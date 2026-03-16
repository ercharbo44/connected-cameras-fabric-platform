# Data Contract — Connected Cameras Platform

This document defines the canonical schemas for all entities in the platform. All downstream consumers (Lakehouse, Warehouse, RTI) must conform to these contracts.

---

## 1. Camera Events (Core Entity)

The primary event stream produced by connected cameras.

### Schema

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `event_id` | `STRING` (UUID) | No | Unique event identifier |
| `camera_id` | `STRING` | No | Camera device identifier |
| `site_id` | `STRING` | No | Physical site where camera is installed |
| `customer_id` | `STRING` | No | Customer who owns the site |
| `event_type` | `STRING` | No | One of: `MotionDetected`, `PersonDetected`, `TamperDetected`, `LowBattery`, `Offline`, `FirmwareUpdated` |
| `severity` | `STRING` | No | One of: `Info`, `Low`, `Medium`, `High`, `Critical` |
| `timestamp` | `TIMESTAMP` | No | UTC timestamp when the event occurred |
| `confidence` | `DOUBLE` | Yes | Detection confidence score (0.0–1.0), applicable for `MotionDetected`, `PersonDetected` |
| `metadata` | `STRING` (JSON) | Yes | Optional JSON payload (bounding boxes, firmware version, battery level, etc.) |

### Event Type → Severity Mapping (Default)

| Event Type | Default Severity |
|------------|-----------------|
| `MotionDetected` | `Low` |
| `PersonDetected` | `Medium` |
| `TamperDetected` | `Critical` |
| `LowBattery` | `High` |
| `Offline` | `High` |
| `FirmwareUpdated` | `Info` |

### Sample Record (JSON)

```json
{
  "event_id": "evt-a1b2c3d4-5678-90ab-cdef-1234567890ab",
  "camera_id": "CAM-00142",
  "site_id": "SITE-0023",
  "customer_id": "CUST-007",
  "event_type": "PersonDetected",
  "severity": "Medium",
  "timestamp": "2026-03-16T14:32:07.123Z",
  "confidence": 0.92,
  "metadata": "{\"bounding_boxes\": [{\"x\": 120, \"y\": 80, \"w\": 60, \"h\": 180}]}"
}
```

---

## 2. Cameras (Reference Entity)

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `camera_id` | `STRING` | No | Primary key |
| `camera_model` | `STRING` | No | Hardware model name |
| `firmware_version` | `STRING` | No | Current firmware version |
| `install_date` | `DATE` | No | Date camera was installed |
| `site_id` | `STRING` | No | FK → Sites |
| `customer_id` | `STRING` | No | FK → Customers |
| `is_active` | `BOOLEAN` | No | Whether the camera is currently active |

---

## 3. Sites (Reference Entity)

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `site_id` | `STRING` | No | Primary key |
| `site_name` | `STRING` | No | Human-readable site name |
| `address` | `STRING` | Yes | Physical address |
| `city` | `STRING` | No | City |
| `country` | `STRING` | No | ISO 3166-1 alpha-2 country code |
| `timezone` | `STRING` | No | IANA timezone (e.g., `Europe/Paris`) |
| `customer_id` | `STRING` | No | FK → Customers |

---

## 4. Customers (Reference Entity)

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `customer_id` | `STRING` | No | Primary key |
| `customer_name` | `STRING` | No | Company or individual name |
| `industry` | `STRING` | No | Industry vertical (e.g., `Retail`, `Logistics`, `Residential`) |
| `tier` | `STRING` | No | Service tier: `Standard`, `Premium`, `Enterprise` |
| `country` | `STRING` | No | ISO 3166-1 alpha-2 |
| `created_date` | `DATE` | No | Customer onboarding date |

---

## 5. Warehouse Star Schema (Derived)

### `dim_camera`
Mirrors the Cameras reference entity with surrogate key.

### `dim_site`
Mirrors the Sites reference entity with surrogate key.

### `dim_customer`
Mirrors the Customers reference entity with surrogate key.

### `dim_event_type`
Static dimension with one row per event type + severity mapping.

### `fact_camera_events_daily`

| Column | Type | Description |
|--------|------|-------------|
| `date_key` | `INT` | YYYYMMDD format |
| `camera_key` | `INT` | FK → dim_camera |
| `site_key` | `INT` | FK → dim_site |
| `customer_key` | `INT` | FK → dim_customer |
| `event_type_key` | `INT` | FK → dim_event_type |
| `event_count` | `INT` | Total events in the day |
| `avg_confidence` | `DECIMAL(5,4)` | Average confidence score |
| `min_confidence` | `DECIMAL(5,4)` | Minimum confidence score |
| `max_confidence` | `DECIMAL(5,4)` | Maximum confidence score |

### `fact_alerts`

| Column | Type | Description |
|--------|------|-------------|
| `alert_id` | `BIGINT` | Surrogate key |
| `date_key` | `INT` | YYYYMMDD format |
| `camera_key` | `INT` | FK → dim_camera |
| `site_key` | `INT` | FK → dim_site |
| `customer_key` | `INT` | FK → dim_customer |
| `alert_type` | `NVARCHAR(50)` | Alert classification |
| `alert_timestamp` | `DATETIME2` | When the alert was raised |
| `source_event_id` | `NVARCHAR(100)` | Reference to originating event |
| `is_resolved` | `BIT` | Whether alert has been resolved |

---

## 6. RTI Schema (KQL Database)

### `CameraEvents` table

| Column | Type (KQL) | Description |
|--------|-----------|-------------|
| `EventId` | `string` | Unique event identifier |
| `CameraId` | `string` | Camera device identifier |
| `SiteId` | `string` | Site identifier |
| `CustomerId` | `string` | Customer identifier |
| `EventType` | `string` | Event classification |
| `Severity` | `string` | Severity level |
| `Timestamp` | `datetime` | Event timestamp (UTC) |
| `Confidence` | `real` | Detection confidence |
| `Metadata` | `dynamic` | Optional JSON payload |
| `IngestionTime` | `datetime` | When event arrived in KQL DB |

### `Alerts` table

| Column | Type (KQL) | Description |
|--------|-----------|-------------|
| `AlertId` | `string` | Alert identifier |
| `CameraId` | `string` | Source camera |
| `SiteId` | `string` | Source site |
| `AlertType` | `string` | Alert classification |
| `Severity` | `string` | Alert severity |
| `Timestamp` | `datetime` | Alert timestamp |
| `Details` | `dynamic` | Alert context |

---

## Versioning

This contract is versioned. Breaking changes require an ADR and a migration plan.

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-03-16 | Initial contract |
