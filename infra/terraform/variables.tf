# ──────────────────────────────────────
# Input variables
# ──────────────────────────────────────

variable "subscription_id" {
  description = "Azure subscription ID."
  type        = string
}

variable "location" {
  description = "Azure region for all resources."
  type        = string
  default     = "westeurope"
}

variable "environment" {
  description = "Deployment environment: dev, test, or prod."
  type        = string

  validation {
    condition     = contains(["dev", "test", "prod"], var.environment)
    error_message = "Environment must be one of: dev, test, prod."
  }
}

variable "fabric_capacity_sku" {
  description = "Fabric capacity SKU (e.g., F2, F4, F64)."
  type        = string
  default     = "F2"
}

variable "fabric_admin_members" {
  description = "List of Entra ID UPNs or object IDs for Fabric capacity admins."
  type        = list(string)
}

variable "domains" {
  description = "List of data domain names. A workspace is created per domain per environment."
  type        = list(string)
  default     = ["sales", "finance", "operations"]
}

variable "log_retention_days" {
  description = "Log Analytics workspace retention in days."
  type        = number
  default     = 90
}
