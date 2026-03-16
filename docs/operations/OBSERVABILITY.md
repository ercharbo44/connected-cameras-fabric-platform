# Observability & Monitoring Guide

This document describes the observability strategy for the Fabric data platform.

---

## Monitoring Stack

```
┌──────────────────────────────────────────────────────────────┐
│                    OBSERVABILITY LAYERS                       │
│                                                              │
│  ┌────────────────┐  ┌───────────────┐  ┌────────────────┐ │
│  │ Infrastructure  │  │  Data Ops     │  │  Data Quality  │ │
│  │                 │  │               │  │                │ │
│  │ Capacity Metrics│  │ Pipeline runs │  │ dbt tests      │ │
│  │ App (Fabric)    │  │ Monitoring Hub│  │ Great Expect.  │ │
│  │                 │  │ Log Analytics │  │ Freshness SLAs │ │
│  │ CU utilization  │  │ Spark UI      │  │ Null checks    │ │
│  │ Throttling      │  │ DMVs / KQL    │  │ Row counts     │ │
│  └────────────────┘  └───────────────┘  └────────────────┘ │
│                                                              │
│  ┌────────────────┐  ┌───────────────┐                      │
│  │ Governance      │  │  FinOps       │                      │
│  │                 │  │               │                      │
│  │ Purview lineage │  │ CU cost per   │                      │
│  │ Sensitivity     │  │  domain/WS    │                      │
│  │ labels          │  │ Chargeback    │                      │
│  │ Access audits   │  │ Trend analysis│                      │
│  └────────────────┘  └───────────────┘                      │
└──────────────────────────────────────────────────────────────┘
```

## Key Metrics

| Metric | Source | Threshold | Action |
|--------|--------|-----------|--------|
| CU utilization (%) | Capacity Metrics App | > 70% sustained (15 min) | Alert → scale review |
| Pipeline failure rate | Monitoring Hub | > 0 failures | Alert → on-call |
| Pipeline duration drift | Log Analytics | > 2× historical P95 | Investigate |
| dbt test failures | dbt CI / scheduled run | > 0 failures | Block Gold refresh |
| Data freshness (Gold) | Custom Spark check | > SLA window | Alert → on-call |
| DirectLake fallback rate | DMV / Semantic Model | > 0 fallbacks | Review DAX model |
| Mirroring latency | Monitoring Hub | > SLA (e.g., 5 min) | Alert → investigate source |

## Setup Checklist

- [ ] Enable Fabric Diagnostic Settings → Log Analytics workspace
- [ ] Install Capacity Metrics App in each capacity
- [ ] Configure Purview auto-scan for Fabric workspaces
- [ ] Schedule dbt test runs post-Gold refresh
- [ ] Build FinOps chargeback dashboard (Gold Lakehouse)
- [ ] Set up alerting rules in Azure Monitor
