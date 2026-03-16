-- ============================================================
-- 02_create_dimensions.sql
-- Star schema dimension tables for Connected Cameras
-- ============================================================

-- ---------- dim_customer ----------
CREATE TABLE dbo.dim_customer (
    customer_key    INT             IDENTITY(1,1) NOT NULL,
    customer_id     NVARCHAR(20)    NOT NULL,
    customer_name   NVARCHAR(200)   NOT NULL,
    industry        NVARCHAR(50)    NOT NULL,
    tier            NVARCHAR(20)    NOT NULL,
    country         NVARCHAR(5)     NOT NULL,
    created_date    DATE            NULL,
    CONSTRAINT PK_dim_customer PRIMARY KEY NONCLUSTERED (customer_key)
);
GO

-- Unknown member (for late-arriving facts)
SET IDENTITY_INSERT dbo.dim_customer ON;
INSERT INTO dbo.dim_customer (customer_key, customer_id, customer_name, industry, tier, country)
VALUES (-1, 'UNKNOWN', 'Unknown Customer', 'Unknown', 'Unknown', 'XX');
SET IDENTITY_INSERT dbo.dim_customer OFF;
GO

-- ---------- dim_site ----------
CREATE TABLE dbo.dim_site (
    site_key        INT             IDENTITY(1,1) NOT NULL,
    site_id         NVARCHAR(20)    NOT NULL,
    site_name       NVARCHAR(200)   NOT NULL,
    city            NVARCHAR(100)   NOT NULL,
    country         NVARCHAR(5)     NOT NULL,
    timezone        NVARCHAR(50)    NOT NULL,
    customer_id     NVARCHAR(20)    NOT NULL,
    CONSTRAINT PK_dim_site PRIMARY KEY NONCLUSTERED (site_key)
);
GO

SET IDENTITY_INSERT dbo.dim_site ON;
INSERT INTO dbo.dim_site (site_key, site_id, site_name, city, country, timezone, customer_id)
VALUES (-1, 'UNKNOWN', 'Unknown Site', 'Unknown', 'XX', 'UTC', 'UNKNOWN');
SET IDENTITY_INSERT dbo.dim_site OFF;
GO

-- ---------- dim_camera ----------
CREATE TABLE dbo.dim_camera (
    camera_key          INT             IDENTITY(1,1) NOT NULL,
    camera_id           NVARCHAR(20)    NOT NULL,
    camera_model        NVARCHAR(50)    NOT NULL,
    firmware_version    NVARCHAR(30)    NOT NULL,
    install_date        DATE            NULL,
    site_id             NVARCHAR(20)    NOT NULL,
    customer_id         NVARCHAR(20)    NOT NULL,
    is_active           BIT             NOT NULL DEFAULT 1,
    CONSTRAINT PK_dim_camera PRIMARY KEY NONCLUSTERED (camera_key)
);
GO

SET IDENTITY_INSERT dbo.dim_camera ON;
INSERT INTO dbo.dim_camera (camera_key, camera_id, camera_model, firmware_version, site_id, customer_id, is_active)
VALUES (-1, 'UNKNOWN', 'Unknown', '0.0.0', 'UNKNOWN', 'UNKNOWN', 0);
SET IDENTITY_INSERT dbo.dim_camera OFF;
GO

-- ---------- dim_event_type ----------
CREATE TABLE dbo.dim_event_type (
    event_type_key      INT             IDENTITY(1,1) NOT NULL,
    event_type          NVARCHAR(50)    NOT NULL,
    default_severity    NVARCHAR(20)    NOT NULL,
    description         NVARCHAR(200)   NULL,
    CONSTRAINT PK_dim_event_type PRIMARY KEY NONCLUSTERED (event_type_key)
);
GO

-- Seed static data
INSERT INTO dbo.dim_event_type (event_type, default_severity, description) VALUES
    ('MotionDetected',   'Low',      'Motion triggered recording'),
    ('PersonDetected',   'Medium',   'Person identified in frame'),
    ('TamperDetected',   'Critical', 'Physical tampering suspected'),
    ('LowBattery',       'High',     'Battery below threshold'),
    ('Offline',          'High',     'Camera disconnected'),
    ('FirmwareUpdated',  'Info',     'OTA firmware update completed');
GO

SET IDENTITY_INSERT dbo.dim_event_type ON;
INSERT INTO dbo.dim_event_type (event_type_key, event_type, default_severity, description)
VALUES (-1, 'Unknown', 'Unknown', 'Unknown event type');
SET IDENTITY_INSERT dbo.dim_event_type OFF;
GO
