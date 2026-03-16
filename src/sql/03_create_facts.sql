-- ============================================================
-- 03_create_facts.sql
-- Star schema fact tables for Connected Cameras
-- ============================================================

-- ---------- fact_camera_events_daily ----------
-- Grain: one row per camera × event_type × day
CREATE TABLE dbo.fact_camera_events_daily (
    date_key            INT             NOT NULL,
    camera_key          INT             NOT NULL,
    site_key            INT             NOT NULL,
    customer_key        INT             NOT NULL,
    event_type_key      INT             NOT NULL,
    event_count         INT             NOT NULL,
    avg_confidence      DECIMAL(5,4)    NULL,
    min_confidence      DECIMAL(5,4)    NULL,
    max_confidence      DECIMAL(5,4)    NULL
);
GO

-- ---------- fact_alerts ----------
-- Grain: one row per alert
CREATE TABLE dbo.fact_alerts (
    alert_id            BIGINT          IDENTITY(1,1) NOT NULL,
    date_key            INT             NOT NULL,
    camera_key          INT             NOT NULL,
    site_key            INT             NOT NULL,
    customer_key        INT             NOT NULL,
    alert_type          NVARCHAR(50)    NOT NULL,
    alert_timestamp     DATETIME2       NOT NULL,
    source_event_id     NVARCHAR(100)   NULL,
    is_resolved         BIT             NOT NULL DEFAULT 0,
    CONSTRAINT PK_fact_alerts PRIMARY KEY NONCLUSTERED (alert_id)
);
GO
