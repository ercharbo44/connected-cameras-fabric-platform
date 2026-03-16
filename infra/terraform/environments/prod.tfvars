# ──────────────────────────────────────
# PROD environment
# ──────────────────────────────────────
environment          = "prod"
location             = "westeurope"
subscription_id      = "__REPLACE_WITH_SUBSCRIPTION_ID__"
fabric_capacity_sku  = "F64"
fabric_admin_members = ["admin@contoso.com", "platform-lead@contoso.com"]
domains              = ["sales", "finance", "operations"]
log_retention_days   = 365
