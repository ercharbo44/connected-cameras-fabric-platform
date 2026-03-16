# Platform Overview — Connected Cameras Data Platform

## Purpose

This repository contains all artifacts needed to deploy and operate a **Microsoft Fabric** data platform for a connected cameras company. The platform ingests, stores, transforms, and serves camera event data across three workloads:

| Workload | Engine | Purpose |
|----------|--------|---------|
| **Lakehouse** | Spark + Delta Lake | Batch analytics — Medallion architecture (Bronze / Silver / Gold) |
| **Warehouse** | T-SQL | BI-optimized star schema serving layer |
| **Real-Time Intelligence (RTI)** | KQL + Eventstreams | Live monitoring, anomaly detection, alerting |

## Business Context

The company sells connected cameras deployed across customer sites. Each camera emits telemetry events:

| Event Type | Description | Severity |
|------------|-------------|----------|
| `MotionDetected` | Motion triggered recording | Low |
| `PersonDetected` | Person identified in frame | Medium |
| `TamperDetected` | Physical tampering suspected | Critical |
| `LowBattery` | Battery below threshold | High |
| `Offline` | Camera disconnected | High |
| `FirmwareUpdated` | OTA firmware update completed | Info |

## Architecture Diagram

```
                              ┌──────────────────────────────┐
                              │       DATA SOURCES           │
                              │                              │
                              │  Camera Events (streaming)   │
                              │  Reference Data (batch CSV)  │
                              └──────────┬───────────────────┘
                                         │
          ┌──────────────────────────────┼──────────────────────────────┐
          │                              │                              │
          ▼                              ▼                              ▼
 ┌─────────────────┐        ┌────────────────────┐        ┌────────────────────┐
 │   LAKEHOUSE     │        │    WAREHOUSE       │        │       RTI          │
 │                 │        │                    │        │                    │
 │  Bronze (raw)   │        │  dim_camera        │        │  Eventstream       │
 │  Silver (clean) │───────►│  dim_site          │        │    ▼               │
 │  Gold (curated) │        │  dim_customer      │        │  KQL Database      │
 │                 │        │  dim_event_type    │        │  (CameraEvents)    │
 │  Delta Lake     │        │  fact_events_daily │        │    ▼               │
 │                 │        │  fact_alerts       │        │  RT Dashboard      │
 └─────────────────┘        └────────────────────┘        │  Activator (alerts)│
                                                          └────────────────────┘
```

## Data Flow

1. **Batch path**: CSV/Parquet reference data → Lakehouse Bronze → Silver → Gold → Warehouse star schema → Power BI (DirectLake)
2. **Real-time path**: Camera event stream → Eventstream → KQL Database → Real-Time Dashboard + Activator alerts
3. **Convergence**: KQL Database events available in OneLake via one-lake-availability → Lakehouse reads for daily batch rollups

## Repository Layout

```
FabricRoadshow/
├── docs/                         ← Documentation
│   ├── platform-overview.md      ← This file
│   ├── data-contract.md          ← Entity schemas and contracts
│   ├── naming-conventions.md     ← Naming standards
│   ├── runbook.md                ← Operations runbook
│   └── adr/                      ← Architecture Decision Records
├── fabric/                       ← Fabric workspace configuration
│   ├── lakehouse/                ← Lakehouse metadata & notes
│   ├── warehouse/                ← Warehouse DDL & load scripts
│   └── rti/                      ← RTI configuration (Eventstream, KQL DB)
├── src/                          ← All runnable code
│   ├── notebooks/                ← Spark notebooks (PySpark)
│   ├── sql/                      ← T-SQL scripts (Warehouse)
│   └── kql/                      ← KQL scripts (RTI)
├── .github/workflows/            ← CI/CD pipelines
└── infra/terraform/              ← Infrastructure-as-Code
```

## Environments

| Environment | Capacity | Branch | Purpose |
|-------------|----------|--------|---------|
| dev | F2 | `develop` | Development and experimentation |
| test | F4 | `release/*` | Integration testing and UAT |
| prod | F64 | `main` | Production workloads |
