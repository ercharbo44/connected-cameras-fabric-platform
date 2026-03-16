# ──────────────────────────────────────
# Local values / common tags
# ──────────────────────────────────────

locals {
  common_tags = {
    project     = "fabric-data-platform"
    environment = var.environment
    managed-by  = "terraform"
    cost-center = "data-platform"
  }
}
