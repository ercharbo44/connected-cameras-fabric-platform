# Real-Time Dashboard Specification

## Dashboard: Connected Cameras — Operations Monitor
**Name**: `rtd_cameras_{env}`
**Data source**: KQL Database `kqldb_cameras_{env}`
**Auto-refresh**: 30 seconds

---

## Layout (4 × 3 grid)

```
┌──────────────────────┬──────────────────────┬──────────────────────┐
│   TILE 1             │   TILE 2             │   TILE 3             │
│   Events / Minute    │   Critical Events    │   Offline Cameras    │
│   (Line chart)       │   (Stat / Big number)│   (Table)            │
├──────────────────────┼──────────────────────┼──────────────────────┤
│   TILE 4             │   TILE 5             │   TILE 6             │
│   Events by Type     │   Top 10 Cameras     │   Anomaly Spikes     │
│   (Pie chart)        │   (Bar chart)        │   (Table, red bg)    │
├──────────────────────┼──────────────────────┼──────────────────────┤
│   TILE 7             │   TILE 8             │   TILE 9             │
│   Events by Site     │   Battery Health     │   Ingestion Latency  │
│   (Stacked area)     │   (Table)            │   (Stat: p95 ms)     │
├──────────────────────┴──────────────────────┴──────────────────────┤
│   TILE 10                                                          │
│   Event Timeline — Full Width (Timechart)                          │
└────────────────────────────────────────────────────────────────────┘
```

---

## Tile Definitions

### Tile 1: Events per Minute (Line Chart)
```kql
CameraEvents
| where Timestamp > ago(30m)
| summarize EventCount = count() by bin(Timestamp, 1m)
| order by Timestamp asc
| render linechart with (title="Events per Minute", xtitle="Time", ytitle="Count")
```
- **Visual**: Line chart
- **X-axis**: Timestamp (1-min bins)
- **Y-axis**: EventCount

### Tile 2: Critical Events — Last 5 min (Stat)
```kql
CameraEvents
| where Timestamp > ago(5m)
| where Severity in ("High", "Critical")
| count
```
- **Visual**: Stat (big number)
- **Conditional**: Red if > 10, Yellow if > 5, Green otherwise

### Tile 3: Offline Cameras — Last 5 min (Table)
```kql
OfflineCameras(5)
```
- **Visual**: Table
- **Columns**: CameraId, SiteId, CustomerId, LastOffline

### Tile 4: Events by Type — Last 1 hour (Pie Chart)
```kql
CameraEvents
| where Timestamp > ago(1h)
| summarize Count = count() by EventType
| render piechart with (title="Events by Type")
```
- **Visual**: Pie chart
- **Color mapping**: Critical=Red, High=Orange, Medium=Yellow, Low=Green, Info=Blue

### Tile 5: Top 10 Cameras by Critical Events (Bar Chart)
```kql
TopCamerasByCriticalEvents(1)
| take 10
| render barchart with (title="Top 10 Cameras (Critical)", xtitle="Camera", ytitle="Count")
```
- **Visual**: Horizontal bar chart

### Tile 6: Anomaly Spikes (Table)
```kql
AnomalySpikes()
```
- **Visual**: Table with conditional formatting
- **Highlight**: Ratio > 5 in red background

### Tile 7: Events by Site — Last 30 min (Stacked Area)
```kql
CameraEvents
| where Timestamp > ago(30m)
| summarize EventCount = count() by SiteId, bin(Timestamp, 1m)
| render areachart with (title="Events by Site")
```
- **Visual**: Stacked area chart
- **Series**: SiteId

### Tile 8: Battery Health — Cameras with Repeated Low Battery (Table)
```kql
CameraEvents
| where Timestamp > ago(24h)
| where EventType == "LowBattery"
| summarize LowBatteryCount = count(), LastSeen = max(Timestamp) by CameraId, SiteId
| where LowBatteryCount >= 2
| order by LowBatteryCount desc
| take 15
```
- **Visual**: Table
- **Highlight**: LowBatteryCount >= 5 in red

### Tile 9: Ingestion Latency p95 (Stat)
```kql
CameraEvents
| where Timestamp > ago(15m)
| extend IngestionLag = IngestionTime - Timestamp
| summarize P95 = percentile(IngestionLag, 95) / 1ms
```
- **Visual**: Stat (big number, ms)
- **Conditional**: Red if > 5000, Yellow if > 2000, Green otherwise

### Tile 10: Event Timeline — 7 Days (Timechart, Full Width)
```kql
CameraEvents
| where Timestamp > ago(7d)
| summarize EventCount = count() by bin(Timestamp, 1h), EventType
| render timechart with (title="Event Timeline — 7 Days")
```
- **Visual**: Multi-series time chart (full width)
- **Series**: EventType

---

## Parameters (Dashboard-Level)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `TimeRange` | timerange | Last 1 hour | Global time filter applied to all tiles |
| `SiteFilter` | multi-select | All | Filter by SiteId |
| `CustomerFilter` | multi-select | All | Filter by CustomerId |
| `SeverityFilter` | multi-select | All | Filter by Severity |
