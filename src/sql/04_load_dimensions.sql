-- ============================================================
-- 04_load_dimensions.sql
-- Load dimensions from Lakehouse Gold tables
-- ============================================================
-- Uses cross-database queries from Warehouse to Lakehouse.
-- Syntax: SELECT * FROM <lakehouse_name>.<schema>.table
--
-- Replace `lh_cameras_dev` with the actual Lakehouse name
-- in the target environment.
-- ============================================================

-- ---------- Load dim_customer ----------
TRUNCATE TABLE dbo.dim_customer;
GO
SET IDENTITY_INSERT dbo.dim_customer ON;

-- Re-insert unknown member
INSERT INTO dbo.dim_customer (customer_key, customer_id, customer_name, industry, tier, country)
VALUES (-1, 'UNKNOWN', 'Unknown Customer', 'Unknown', 'Unknown', 'XX');

SET IDENTITY_INSERT dbo.dim_customer OFF;

INSERT INTO dbo.dim_customer (customer_id, customer_name, industry, tier, country, created_date)
SELECT
    customer_id,
    customer_name,
    industry,
    tier,
    country,
    created_date
FROM lh_cameras_dev.dbo.gold_customers;
GO

-- ---------- Load dim_site ----------
TRUNCATE TABLE dbo.dim_site;
GO
SET IDENTITY_INSERT dbo.dim_site ON;

INSERT INTO dbo.dim_site (site_key, site_id, site_name, city, country, timezone, customer_id)
VALUES (-1, 'UNKNOWN', 'Unknown Site', 'Unknown', 'XX', 'UTC', 'UNKNOWN');

SET IDENTITY_INSERT dbo.dim_site OFF;

INSERT INTO dbo.dim_site (site_id, site_name, city, country, timezone, customer_id)
SELECT
    site_id,
    site_name,
    city,
    country,
    timezone,
    customer_id
FROM lh_cameras_dev.dbo.gold_sites;
GO

-- ---------- Load dim_camera ----------
TRUNCATE TABLE dbo.dim_camera;
GO
SET IDENTITY_INSERT dbo.dim_camera ON;

INSERT INTO dbo.dim_camera (camera_key, camera_id, camera_model, firmware_version, site_id, customer_id, is_active)
VALUES (-1, 'UNKNOWN', 'Unknown', '0.0.0', 'UNKNOWN', 'UNKNOWN', 0);

SET IDENTITY_INSERT dbo.dim_camera OFF;

INSERT INTO dbo.dim_camera (camera_id, camera_model, firmware_version, install_date, site_id, customer_id, is_active)
SELECT
    camera_id,
    camera_model,
    firmware_version,
    install_date,
    site_id,
    customer_id,
    CAST(is_active AS BIT)
FROM lh_cameras_dev.dbo.gold_cameras;
GO

-- dim_event_type is static — already seeded in 02_create_dimensions.sql
