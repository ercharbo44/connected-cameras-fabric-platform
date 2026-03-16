# ──────────────────────────────────────
# Module: Log Analytics Workspace
# ──────────────────────────────────────
# Central observability sink for Fabric diagnostic logs,
# pipeline metrics, and capacity telemetry.

variable "resource_group_name" {
  type = string
}

variable "location" {
  type = string
}

variable "environment" {
  type = string
}

variable "retention_days" {
  type    = number
  default = 90
}

variable "tags" {
  type    = map(string)
  default = {}
}

resource "azurerm_log_analytics_workspace" "platform" {
  name                = "law-fabric-platform-${var.environment}"
  resource_group_name = var.resource_group_name
  location            = var.location
  sku                 = "PerGB2018"
  retention_in_days   = var.retention_days

  tags = var.tags
}

output "workspace_id" {
  description = "Log Analytics workspace resource ID."
  value       = azurerm_log_analytics_workspace.platform.id
}

output "workspace_customer_id" {
  description = "Log Analytics workspace customer ID (for agents)."
  value       = azurerm_log_analytics_workspace.platform.workspace_id
}
