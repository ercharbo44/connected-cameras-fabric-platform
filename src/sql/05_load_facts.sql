-- ============================================================
-- 05_load_facts.sql
-- Load fact tables from Lakehouse Gold
-- ============================================================
-- Cross-database query from Warehouse to Lakehouse.
-- Surrogate key lookup via JOIN to dimension tables.
--
-- Replace `lh_cameras_dev` with actual Lakehouse name.
-- ============================================================

-- ---------- Load fact_camera_events_daily ----------

-- Full refresh strategy (truncate + reload).
-- For incremental: add WHERE date_key > (SELECT MAX(date_key) FROM dbo.fact_camera_events_daily)
TRUNCATE TABLE dbo.fact_camera_events_daily;
GO

INSERT INTO dbo.fact_camera_events_daily (
    date_key,
    camera_key,
    site_key,
    customer_key,
    event_type_key,
    event_count,
    avg_confidence,
    min_confidence,
    max_confidence
)
SELECT
    g.date_key,
    COALESCE(dc.camera_key, -1)         AS camera_key,
    COALESCE(ds.site_key, -1)           AS site_key,
    COALESCE(dcu.customer_key, -1)      AS customer_key,
    COALESCE(det.event_type_key, -1)    AS event_type_key,
    g.event_count,
    CAST(g.avg_confidence AS DECIMAL(5,4)),
    CAST(g.min_confidence AS DECIMAL(5,4)),
    CAST(g.max_confidence AS DECIMAL(5,4))
FROM lh_cameras_dev.dbo.gold_camera_events_daily AS g
LEFT JOIN dbo.dim_camera     AS dc  ON g.camera_id   = dc.camera_id
LEFT JOIN dbo.dim_site       AS ds  ON g.site_id     = ds.site_id
LEFT JOIN dbo.dim_customer   AS dcu ON g.customer_id  = dcu.customer_id
LEFT JOIN dbo.dim_event_type AS det ON g.event_type   = det.event_type;
GO

-- ---------- Validate ----------
SELECT
    COUNT(*)              AS total_rows,
    COUNT(DISTINCT date_key) AS distinct_dates,
    MIN(date_key)         AS earliest_date,
    MAX(date_key)         AS latest_date
FROM dbo.fact_camera_events_daily;
GO
