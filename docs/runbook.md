# Operations Runbook

Procedures for validating, monitoring, and troubleshooting the Connected Cameras data platform.

---

## 1. Daily Health Checks

### 1.1 Lakehouse — Batch Ingestion

| Check | Method | Expected |
|-------|--------|----------|
| Bronze tables refreshed | Spark: `SELECT MAX(__ingestion_ts) FROM bronze_batch_events` | Within last 24 h |
| Silver row count | Spark: compare Silver count vs. Bronze count | Delta < 1% (dedup only) |
| Gold aggregation | Spark: `SELECT MAX(event_date) FROM gold_camera_events_daily` | Yesterday's date |
| No null PKs in Silver | dbt test or Spark assertion | 0 nulls |

### 1.2 Warehouse — Serving Layer

| Check | Method | Expected |
|-------|--------|----------|
| Fact table freshness | `SELECT MAX(date_key) FROM fact_camera_events_daily` | Yesterday as YYYYMMDD |
| Dimension completeness | `SELECT COUNT(*) FROM dim_camera WHERE camera_key = -1` | Exactly 1 (unknown member) |
| Referential integrity | FK validation query | 0 orphans |

### 1.3 RTI — Real-Time Pipeline

| Check | Method | Expected |
|-------|--------|----------|
| Eventstream running | Fabric Monitoring Hub | Status: Running |
| KQL DB ingestion | `.show ingestion failures` | 0 failures |
| Events per minute | KQL: `CameraEvents \| where Timestamp > ago(5m) \| count` | > 0 |
| Dashboard renders | Open RT Dashboard | All tiles populated |

---

## 2. Incident Response

### 2.1 Batch Pipeline Failure

1. Check Fabric Monitoring Hub → Pipeline runs → find the failed activity
2. Read the error message (common: timeout, source unavailable, schema drift)
3. If source unavailable → check source system status, retry after resolution
4. If schema drift → compare source schema with Bronze expected schema; update notebook if needed
5. Re-run the pipeline from the failed activity (not from scratch)

### 2.2 RTI Eventstream Stopped

1. Check Eventstream status in Monitoring Hub
2. If `Stopped` → check for capacity throttling (Capacity Metrics App)
3. If `Error` → check Eventstream diagnostics; common issues:
   - Event Hub connection string expired → rotate in Key Vault
   - Deserialization error → check incoming event JSON format
4. Restart Eventstream; monitor for 5 minutes
5. If recurring → escalate to platform team

### 2.3 KQL DB Ingestion Lag

1. Run `.show ingestion failures` in KQL DB
2. Check `IngestionTime - Timestamp` delta for recent events
3. If lag > 5 min → check Eventstream throughput and capacity utilization
4. Consider increasing Eventhouse cache or adjusting retention

---

## 3. Validation Queries

### Lakehouse (Spark SQL)

```sql
-- Bronze freshness
SELECT MAX(__ingestion_ts) AS last_ingestion FROM bronze_batch_events;

-- Silver vs Bronze count
SELECT
  (SELECT COUNT(*) FROM silver_camera_events) AS silver_count,
  (SELECT COUNT(*) FROM bronze_batch_events) AS bronze_count;

-- Gold completeness
SELECT event_date, COUNT(*) AS rows
FROM gold_camera_events_daily
GROUP BY event_date
ORDER BY event_date DESC
LIMIT 7;
```

### Warehouse (T-SQL)

```sql
-- Fact freshness
SELECT MAX(date_key) AS latest_date FROM dbo.fact_camera_events_daily;

-- Orphan check
SELECT COUNT(*) AS orphans
FROM dbo.fact_camera_events_daily f
LEFT JOIN dbo.dim_camera d ON f.camera_key = d.camera_key
WHERE d.camera_key IS NULL;
```

### KQL

```kql
// Events in last 5 minutes
CameraEvents
| where Timestamp > ago(5m)
| summarize Count=count() by bin(Timestamp, 1m)
| order by Timestamp desc

// Ingestion lag
CameraEvents
| where Timestamp > ago(1h)
| extend Lag = IngestionTime - Timestamp
| summarize avg(Lag), max(Lag), percentile(Lag, 95)
```

---

## 4. Scaling & Cost Notes

### Batch (Lakehouse)

- Spark pools auto-scale within the Fabric capacity CU budget
- To reduce Spark cost: optimize Delta tables (`OPTIMIZE`, `VACUUM`, `ZORDER`)
- Schedule batch pipelines during off-peak hours to avoid CU contention

### Warehouse

- Warehouse compute shares capacity CUs with other workloads
- Use `DirectLake` semantic models to avoid Import refresh cost
- Monitor DMVs for long-running queries

### RTI

- **Eventstream throughput**: max events/sec depends on capacity SKU
- **KQL DB retention**: set hot cache for 7–30 days; cold storage for long-term
- **Partitioning**: KQL auto-partitions by ingestion time; ensure `Timestamp` is used in queries
- **Cost driver**: CU per ingested GB/day — monitor via Capacity Metrics App

---

## 5. Scheduled Maintenance

| Task | Frequency | Owner |
|------|-----------|-------|
| Delta OPTIMIZE + VACUUM on Silver/Gold | Weekly | Data Engineering |
| Review KQL DB retention policy | Monthly | Platform Team |
| Rotate Key Vault secrets | Per expiry policy | Security Team |
| Capacity utilization review | Monthly | FinOps |
| dbt test full suite | Daily (post-Gold refresh) | Analytics Engineering |
