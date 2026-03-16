# Fabric Data Platform — Connected Cameras

End-to-end data platform built on **Microsoft Fabric** for a connected cameras company.  
Covers the full Medallion architecture (Bronze → Silver → Gold), a star-schema Warehouse for BI, and Real-Time Intelligence for live monitoring — all managed via Git-based CI/CD.

## Architecture Overview

```
                    ┌──────────────────────────────────────────────────┐
                    │              Microsoft Fabric Tenant              │
  ┌─────────┐      │                                                  │
  │ IoT Hub / │      │  ┌────────────┐   ┌────────────┐   ┌─────────┐ │
  │ Event Hub │─────▶│  │ Eventstream │──▶│ KQL DB     │──▶│ RT Dash │ │
  └─────────┘      │  └────────────┘   │ (Alerts,   │   │ board   │ │
                    │                    │  Anomalies) │   └─────────┘ │
  ┌─────────┐      │  ┌────────────────┴────────────┘               │
  │ CSV /    │      │  │           OneLake (Delta)                    │
  │ Parquet  │─────▶│  │  Bronze ──▶ Silver ──▶ Gold                 │
  │ (batch)  │      │  │  (raw)     (clean)   (curated)              │
  └─────────┘      │  └──────────────┬──────────────┘               │
                    │                 │ cross-db query                 │
                    │  ┌──────────────▼──────────────┐               │
                    │  │       Warehouse (T-SQL)      │               │
                    │  │  dim_customer, dim_site, …   │               │
                    │  │  fact_camera_events_daily     │  ┌─────────┐ │
                    │  │  Row-Level Security           │─▶│ Power BI│ │
                    │  └──────────────────────────────┘  │DirectLake│ │
                    │                                     └─────────┘ │
                    └──────────────────────────────────────────────────┘
```

**Batch path** — CSV/Parquet files land in OneLake, PySpark notebooks promote them through Bronze → Silver → Gold, and the Warehouse loads star-schema tables via cross-database queries.

**Real-time path** — Eventstreams ingest camera events into a KQL database for sub-second dashboards and Activator alerting rules.

## Repository Structure

```
FabricRoadshow/
│
├── src/
│   ├── data_generator/             ← Synthetic data generators
│   │   ├── generate_batch.py       ← Batch: CSV + daily Parquet files
│   │   └── generate_stream.py      ← Real-time: JSON-lines to stdout
│   ├── notebooks/                  ← PySpark notebooks (Lakehouse)
│   │   ├── 01_bronze_ingest.py     ← Landing → Bronze Delta tables
│   │   ├── 02_silver_transform.py  ← Dedup, schema enforce, quality filter
│   │   └── 03_gold_curate.py       ← Business dims + daily aggregate fact
│   ├── sql/                        ← Warehouse T-SQL scripts
│   │   ├── 01_create_schemas.sql   ← staging & security schemas
│   │   ├── 02_create_dimensions.sql
│   │   ├── 03_create_facts.sql
│   │   ├── 04_load_dimensions.sql  ← Cross-db from Lakehouse Gold
│   │   ├── 05_load_facts.sql       ← Surrogate key lookups
│   │   └── 06_create_rls.sql       ← Customer-level Row-Level Security
│   └── kql/                        ← Real-Time Intelligence
│       ├── DatabaseSchema.kql      ← Tables, policies, functions
│       ├── SavedQueries.kql        ← 10 investigation queries
│       ├── DashboardSpec.md        ← RT Dashboard tile definitions
│       ├── EventstreamPlan.md      ← Ingestion & routing plan
│       └── ActivatorRules.md       ← Alerting rules (offline, tamper, spike)
│
├── infra/terraform/                ← Infrastructure-as-Code
│   ├── main.tf                     ← Root module (capacity + workspaces)
│   ├── modules/                    ← fabric-capacity, fabric-workspaces,
│   │                                  log-analytics, key-vault
│   └── environments/               ← dev / test / prod tfvars
│
├── transform/
│   ├── dbt/                        ← dbt-fabric project (SQL transforms)
│   └── notebooks/                  ← Additional Spark transform templates
│
├── fabric/                         ← Fabric workspace configuration
│   ├── config/{dev,test,prod}.yaml ← Workspace IDs per environment
│   ├── security/                   ← RLS scripts (T-SQL + KQL)
│   └── pipelines/                  ← Pipeline definitions (Git-synced)
│
├── docs/                           ← Documentation
│   ├── architecture/DESIGN.md      ← Target architecture + 11 ADRs
│   ├── adr/                        ← Domain-specific ADRs (101–104)
│   ├── platform-overview.md        ← Connected cameras context
│   ├── data-contract.md            ← Canonical schemas (source of truth)
│   ├── naming-conventions.md       ← Naming standards for all artifacts
│   ├── runbook.md                  ← Operational runbook
│   └── operations/                 ← Env promotion, observability, FinOps
│
├── sample_data/                    ← Generated test data (CSV + Parquet)
├── .github/workflows/              ← CI/CD (Terraform, Fabric, dbt, lint)
├── Quickstart.md                   ← Step-by-step deployment guide
├── CONTRIBUTING.md                 ← Developer onboarding & PR workflow
└── README.md                       ← This file
```

## Quick Start

```bash
# 1. Clone
git clone <repo-url> && cd FabricRoadshow

# 2. Install pre-commit hooks
pip install pre-commit && pre-commit install

# 3. Generate sample data
pip install pyarrow
python src/data_generator/generate_batch.py --output-dir ./sample_data --days 30

# 4. Follow the full deployment guide
open Quickstart.md
```

See [Quickstart.md](Quickstart.md) for the complete end-to-end walkthrough.

## Key Documentation

| Document | Description |
|----------|-------------|
| [Architecture Design](docs/architecture/DESIGN.md) | Target architecture, key decisions, 11 ADRs |
| [Platform Overview](docs/platform-overview.md) | Connected cameras context and data flows |
| [Data Contract](docs/data-contract.md) | Canonical schemas — single source of truth |
| [Naming Conventions](docs/naming-conventions.md) | Naming standards for every artifact type |
| [Runbook](docs/runbook.md) | Health checks, incident response, validation |
| [Environment Promotion](docs/operations/ENVIRONMENT_PROMOTION.md) | dev → test → prod workflow |
| [Observability](docs/operations/OBSERVABILITY.md) | Monitoring, alerting, data quality |
| [FinOps](docs/operations/FINOPS.md) | Capacity management and cost control |
| [Contributing](CONTRIBUTING.md) | Developer setup and PR conventions |

## Technology Stack

| Concern | Technology | Rationale |
|---------|-----------|-----------|
| Compute & Storage | Microsoft Fabric (OneLake / Delta) | Unified SaaS analytics platform |
| IaC | Terraform + AzAPI + Fabric provider | Multi-provider, state management |
| Transforms (Spark) | PySpark notebooks | Heavy ETL, schema enforcement, dedup |
| Transforms (SQL) | dbt-fabric | Portable SQL, testing, lineage |
| Real-Time | KQL Database + Eventstreams + Activator | Sub-second dashboards & alerting |
| BI | Power BI DirectLake | Zero-copy reads from Delta tables |
| CI/CD | GitHub Actions | Git-native, environment protection rules |
| Security | Entra ID + T-SQL RLS + KQL RLS + DAX RLS | Defense in depth across all layers |
