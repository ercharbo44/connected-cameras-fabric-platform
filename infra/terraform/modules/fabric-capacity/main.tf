# ──────────────────────────────────────
# Module: Fabric Capacity (via AzAPI)
# ──────────────────────────────────────
# Uses the AzAPI provider because the azurerm provider
# does not yet have a native resource for Fabric capacities.

variable "resource_group_name" {
  type = string
}

variable "location" {
  type = string
}

variable "environment" {
  type = string
}

variable "capacity_sku" {
  type    = string
  default = "F2"
}

variable "admin_members" {
  type = list(string)
}

variable "tags" {
  type    = map(string)
  default = {}
}

resource "azapi_resource" "fabric_capacity" {
  type      = "Microsoft.Fabric/capacities@2023-11-01"
  name      = "fabcap${var.environment}"
  parent_id = "/subscriptions/${data.azurerm_subscription.current.subscription_id}/resourceGroups/${var.resource_group_name}"
  location  = var.location

  body = {
    sku = {
      name = var.capacity_sku
      tier = "Fabric"
    }
    properties = {
      administration = {
        members = var.admin_members
      }
    }
  }

  tags = var.tags
}

data "azurerm_subscription" "current" {}

output "capacity_id" {
  description = "The resource ID of the Fabric capacity."
  value       = azapi_resource.fabric_capacity.id
}

output "capacity_name" {
  description = "The name of the Fabric capacity."
  value       = azapi_resource.fabric_capacity.name
}
