-- ============================================================
-- 06_create_rls.sql
-- Row-Level Security for the Warehouse
-- ============================================================
-- Restricts data visibility by customer_id based on
-- Entra ID group membership.
--
-- Prerequisites:
--   - Entra ID groups: sg-customer-001, sg-customer-002, etc.
--   - Users assigned to appropriate groups
--   - Table `security.user_customer_mapping` populated
-- ============================================================

-- ---------- Mapping table ----------
CREATE TABLE security.user_customer_mapping (
    user_principal  NVARCHAR(200)   NOT NULL,
    customer_id     NVARCHAR(20)    NOT NULL
);
GO

-- ---------- Security predicate function ----------
CREATE FUNCTION security.fn_customer_filter(@customer_key INT)
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
    SELECT 1 AS result
    WHERE
        -- Platform admins see all data
        IS_MEMBER('sg-data-platform-admins') = 1
        -- Users see only their mapped customers
        OR @customer_key IN (
            SELECT dc.customer_key
            FROM dbo.dim_customer AS dc
            INNER JOIN security.user_customer_mapping AS ucm
                ON dc.customer_id = ucm.customer_id
            WHERE ucm.user_principal = SESSION_USER
        );
GO

-- ---------- Security policies ----------
CREATE SECURITY POLICY security.CustomerDataFilter
    ADD FILTER PREDICATE security.fn_customer_filter(customer_key)
        ON dbo.fact_camera_events_daily,
    ADD FILTER PREDICATE security.fn_customer_filter(customer_key)
        ON dbo.fact_alerts
WITH (STATE = OFF);  -- Enable with STATE = ON after validation
GO

-- To enable:
-- ALTER SECURITY POLICY security.CustomerDataFilter WITH (STATE = ON);
