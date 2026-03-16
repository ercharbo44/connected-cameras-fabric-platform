-- ============================================================
-- 01_create_schemas.sql
-- Create helper schemas in the Warehouse
-- ============================================================

-- Staging schema for intermediate load tables
CREATE SCHEMA staging;
GO

-- Security schema for RLS predicates
CREATE SCHEMA security;
GO
