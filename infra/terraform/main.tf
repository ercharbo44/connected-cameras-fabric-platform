# ──────────────────────────────────────────────────────────────
# Terraform root — Fabric Data Platform
# ──────────────────────────────────────────────────────────────
# This configuration provisions:
#   1. Azure Resource Group
#   2. Fabric Capacity (F SKU)
#   3. Fabric Workspaces (per domain × environment)
#   4. Supporting Azure resources (Log Analytics, Key Vault)
#
# Usage:
#   cd infra/terraform
#   terraform init
#   terraform plan -var-file="environments/dev.tfvars"
#   terraform apply -var-file="environments/dev.tfvars"
# ──────────────────────────────────────────────────────────────

terraform {
  required_version = ">= 1.7.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
    azapi = {
      source  = "azure/azapi"
      version = "~> 2.0"
    }
    fabric = {
      source  = "microsoft/fabric"
      version = "~> 0.1"
    }
  }

  # Remote state — configure per environment.
  # Uncomment and set values for your backend.
  # backend "azurerm" {
  #   resource_group_name  = "rg-fabric-tfstate"
  #   storage_account_name = "stfabrictfstate"
  #   container_name       = "tfstate"
  #   key                  = "fabric-platform.tfstate"
  # }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

provider "azapi" {}

provider "fabric" {}

# ──────────────────────────────────────
# Resource Group
# ──────────────────────────────────────
resource "azurerm_resource_group" "platform" {
  name     = "rg-fabric-platform-${var.environment}"
  location = var.location

  tags = local.common_tags
}

# ──────────────────────────────────────
# Modules
# ──────────────────────────────────────
module "fabric_capacity" {
  source = "./modules/fabric-capacity"

  resource_group_name = azurerm_resource_group.platform.name
  location            = var.location
  environment         = var.environment
  capacity_sku        = var.fabric_capacity_sku
  admin_members       = var.fabric_admin_members
  tags                = local.common_tags
}

module "fabric_workspaces" {
  source = "./modules/fabric-workspaces"

  capacity_id = module.fabric_capacity.capacity_id
  environment = var.environment
  domains     = var.domains
}

module "log_analytics" {
  source = "./modules/log-analytics"

  resource_group_name = azurerm_resource_group.platform.name
  location            = var.location
  environment         = var.environment
  retention_days      = var.log_retention_days
  tags                = local.common_tags
}

module "key_vault" {
  source = "./modules/key-vault"

  resource_group_name = azurerm_resource_group.platform.name
  location            = var.location
  environment         = var.environment
  tags                = local.common_tags
}
