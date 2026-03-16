# FinOps Guide — Capacity & Cost Management

This document describes the FinOps strategy for the Fabric data platform.

---

## Capacity Allocation

| Tier | Capacity SKU | Scope | Billing Model |
|------|-------------|-------|---------------|
| **Tier 1 — Prod** | F64 (dedicated) | Production workloads | Reserved (1-yr commitment) |
| **Tier 2 — Prod shared** | F16 (shared) | Lower-priority prod domains | Pay-as-you-go |
| **Dev / Test** | F2–F4 | Development, CI, UAT | Pay-as-you-go (pause when idle) |

## Tagging Strategy

Every Fabric workspace and Azure resource must carry these tags:

| Tag | Example | Purpose |
|-----|---------|---------|
| `cost-center` | `CC-1234` | Financial allocation |
| `domain` | `sales` | Domain ownership |
| `environment` | `prod` | Environment identification |
| `managed-by` | `terraform` | Drift detection |

## Cost Monitoring

1. **Capacity Metrics App** — real-time CU consumption per workspace
2. **Export to Lakehouse** — daily export of capacity metrics for historical trending
3. **Chargeback dashboard** — Power BI report showing CU cost per domain per month
4. **Alerting** — Azure Monitor alert when CU > 70% sustained utilization

## Cost Optimization Levers

- Pause dev/test capacities outside business hours (automated via Azure Automation)
- Use capacity reservation for predictable prod workloads
- Optimize Delta tables (VACUUM, OPTIMIZE, Z-ORDER) to reduce scan CU
- Prefer DirectLake over Import to avoid refresh CU
- Monitor and cap RTI Eventstream throughput

## Quarterly Review Checklist

- [ ] Review CU utilization trends (capacity right-sizing)
- [ ] Validate chargeback allocations with domain leads
- [ ] Identify unused workspaces or artifacts
- [ ] Evaluate reservation vs. pay-as-you-go trade-off
- [ ] Review Eventstream throughput and KQL DB retention policies
