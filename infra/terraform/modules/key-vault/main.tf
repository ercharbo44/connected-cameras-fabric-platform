# ──────────────────────────────────────
# Module: Azure Key Vault
# ──────────────────────────────────────
# Stores secrets (connection strings, SPN credentials)
# used by Fabric pipelines and notebooks.

variable "resource_group_name" {
  type = string
}

variable "location" {
  type = string
}

variable "environment" {
  type = string
}

variable "tags" {
  type    = map(string)
  default = {}
}

data "azurerm_client_config" "current" {}

resource "azurerm_key_vault" "platform" {
  name                      = "kv-fabric-${var.environment}"
  resource_group_name       = var.resource_group_name
  location                  = var.location
  tenant_id                 = data.azurerm_client_config.current.tenant_id
  sku_name                  = "standard"
  purge_protection_enabled  = true
  enable_rbac_authorization = true

  tags = var.tags
}

output "vault_uri" {
  description = "Key Vault URI."
  value       = azurerm_key_vault.platform.vault_uri
}

output "vault_id" {
  description = "Key Vault resource ID."
  value       = azurerm_key_vault.platform.id
}
