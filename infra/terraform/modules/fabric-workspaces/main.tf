# ──────────────────────────────────────
# Module: Fabric Workspaces
# ──────────────────────────────────────
# Creates one workspace per domain for the given environment.
# Uses the Fabric Terraform provider.

variable "capacity_id" {
  description = "Fabric capacity resource ID to assign workspaces to."
  type        = string
}

variable "environment" {
  description = "Environment name (dev, test, prod)."
  type        = string
}

variable "domains" {
  description = "List of data domain names."
  type        = list(string)
}

resource "fabric_workspace" "domain" {
  for_each = toset(var.domains)

  display_name = "${each.value}-${var.environment}"
  description  = "Fabric workspace for domain '${each.value}' in ${var.environment}."
  capacity_id  = var.capacity_id
}

output "workspace_ids" {
  description = "Map of domain name → workspace ID."
  value       = { for k, ws in fabric_workspace.domain : k => ws.id }
}
