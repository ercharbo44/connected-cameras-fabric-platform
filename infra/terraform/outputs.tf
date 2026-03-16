# ──────────────────────────────────────
# Output values
# ──────────────────────────────────────

output "resource_group_name" {
  description = "Name of the platform resource group."
  value       = azurerm_resource_group.platform.name
}

output "fabric_capacity_id" {
  description = "Fabric capacity resource ID."
  value       = module.fabric_capacity.capacity_id
}

output "workspace_ids" {
  description = "Map of domain → workspace ID."
  value       = module.fabric_workspaces.workspace_ids
}

output "log_analytics_workspace_id" {
  description = "Log Analytics workspace resource ID."
  value       = module.log_analytics.workspace_id
}

output "key_vault_uri" {
  description = "Key Vault URI for secret references."
  value       = module.key_vault.vault_uri
}
