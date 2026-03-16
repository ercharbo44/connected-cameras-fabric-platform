-- ──────────────────────────────────────────────────────────────
-- Row-Level Security (RLS) — Warehouse Gold layer
-- ──────────────────────────────────────────────────────────────
-- Apply this script to the Gold warehouse in each environment.
-- Maps Entra ID security groups to data visibility predicates.
--
-- Prerequisites:
--   1. Entra ID groups exist (e.g., sg-sales-emea, sg-sales-apac)
--   2. Users are members of the appropriate groups
-- ──────────────────────────────────────────────────────────────

-- TODO: Uncomment and adapt once Gold tables are deployed.

-- -- Step 1: Create security predicate function
-- CREATE FUNCTION security.fn_region_filter(@region NVARCHAR(50))
-- RETURNS TABLE
-- WITH SCHEMABINDING
-- AS
-- RETURN
--     SELECT 1 AS result
--     WHERE @region IN (
--         SELECT region_code
--         FROM security.user_region_mapping
--         WHERE user_principal = SESSION_USER
--     )
--     OR IS_MEMBER('sg-data-platform-admins') = 1;
--
-- -- Step 2: Create security policy
-- CREATE SECURITY POLICY security.RegionFilter
--     ADD FILTER PREDICATE security.fn_region_filter(region)
--     ON gold.fct_orders
--     WITH (STATE = ON);
--
-- -- Step 3: Column-level security (deny email on fct_orders)
-- DENY SELECT ON gold.dim_customers(email) TO [sg-restricted-users];

PRINT 'RLS/CLS placeholder — implement after Gold tables are deployed.';
