# Fabric Data Platform — Architecture Design Document

| Metadata       | Value                                      |
|----------------|--------------------------------------------|
| Status         | **DRAFT — For Review**                     |
| Author         | Lead Data Platform Architect               |
| Date           | 2026-03-16                                 |
| Target         | Microsoft Fabric (multi-workspace)         |
| Environments   | dev / test / prod                          |

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Guiding Principles](#2-guiding-principles)
3. [High-Level Target Architecture](#3-high-level-target-architecture)
4. [Logical Layers](#4-logical-layers)
5. [Key Architectural Decisions](#5-key-architectural-decisions)
6. [Trade-offs & Risks](#6-trade-offs--risks)
7. [Architecture Decision Records (ADR)](#7-architecture-decision-records-adr)
8. [Next Steps](#8-next-steps)

---

## 1. Executive Summary

This document describes the target-state architecture for an enterprise data platform built on **Microsoft Fabric**. The platform consolidates Lakehouse analytics, SQL-based data warehousing, and Real-Time Intelligence (RTI) under a single SaaS governance boundary while preserving portability where possible.

The design follows a **Medallion (Bronze / Silver / Gold)** layering pattern stored in OneLake, with strict separation of concerns between ingestion, transformation, serving, and consumption. Deployment is fully Git-based, security is Entra ID–centric with row-/column-level security, and observability plus FinOps are first-class capabilities.

---

## 2. Guiding Principles

| # | Principle | Rationale |
|---|-----------|-----------|
| P1 | **Single copy of data in OneLake** | Eliminate data duplication; leverage Delta Lake / Parquet as the canonical format. |
| P2 | **Open formats first** | Delta Lake (Parquet + transaction log) is the default storage format to limit vendor lock-in. |
| P3 | **Git-driven everything** | All artifacts (notebooks, pipelines, warehouse DDL, semantic models) are versioned and deployed through CI/CD. |
| P4 | **Security by design** | Entra ID authentication, workspace-level RBAC, RLS/CLS on serving layers, sensitivity labels on data. |
| P5 | **Observability embedded** | Every layer emits metrics, lineage, and quality signals; dashboards are provisioned at platform inception. |
| P6 | **FinOps accountability** | Capacity consumption is tagged, monitored, and allocated to domain teams from day one. |
| P7 | **Minimal lock-in outside Fabric** | Use Spark / SQL / KQL standard dialects; isolate Fabric-specific APIs behind thin abstraction layers. |

---

## 3. High-Level Target Architecture

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                           CONSUMERS                                          │
│  Power BI (DirectLake)  │  Excel / Copilot  │  External APIs  │  Notebooks  │
└──────────┬───────────────────────┬──────────────────────┬────────────────────┘
           │                       │                      │
┌──────────▼───────────────────────▼──────────────────────▼────────────────────┐
│                         SERVING LAYER (Gold)                                 │
│                                                                              │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────────────────────┐ │
│  │  SQL Analytics   │  │  Semantic Models │  │  KQL Databases (RTI)        │ │
│  │  Endpoint        │  │  (DirectLake)    │  │  + Real-Time Dashboards     │ │
│  │  (Warehouse /    │  │                  │  │                              │ │
│  │   Lakehouse)     │  │  RLS / CLS       │  │  RLS via KQL policies       │ │
│  └─────────────────┘  └─────────────────┘  └──────────────────────────────┘ │
└──────────┬──────────────────────────────────────────────┬────────────────────┘
           │                                              │
┌──────────▼──────────────────────────────────────────────▼────────────────────┐
│                       TRANSFORMATION LAYER                                   │
│                                                                              │
│  ┌──────────────────────────────┐  ┌──────────────────────────────────────┐ │
│  │  Spark Notebooks / Jobs      │  │  dbt-fabric / SQL Stored Procs      │ │
│  │  (Bronze → Silver → Gold)    │  │  (Silver → Gold DWH models)         │ │
│  │                              │  │                              │        │ │
│  │  Schema enforcement          │  │  Business logic, KPIs        │        │ │
│  │  Dedup, SCD Type 2           │  │  Incremental materialization │        │ │
│  └──────────────────────────────┘  └──────────────────────────────────────┘ │
└──────────┬──────────────────────────────────────────────┬────────────────────┘
           │                                              │
┌──────────▼──────────────────────────────────────────────▼────────────────────┐
│                         STORAGE — OneLake                                    │
│                                                                              │
│   Lakehouse (Delta)         Warehouse (managed)       KQL Database           │
│   ┌────────────────┐        ┌──────────────────┐      ┌──────────────────┐  │
│   │ Bronze (raw)   │        │ Gold (star        │      │ Hot store        │  │
│   │ Silver (clean) │        │   schema)         │      │ (streaming data) │  │
│   │ Gold (curated) │        │                   │      │                  │  │
│   └────────────────┘        └──────────────────┘      └──────────────────┘  │
│                                                                              │
│   Format: Delta Lake (Parquet + _delta_log) — open, portable                │
└──────────┬──────────────────────────────────────────────┬────────────────────┘
           │                                              │
┌──────────▼──────────────────────────────────────────────▼────────────────────┐
│                         INGESTION LAYER                                      │
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐   │
│  │  Data Pipelines   │  │  Fabric Mirroring │  │  Eventstreams (RTI)     │   │
│  │  (Copy / Dataflow │  │  (CDC from RDBMS) │  │  (Kafka / Event Hub     │   │
│  │   Gen2)           │  │                   │  │   → KQL DB)             │   │
│  └──────────────────┘  └──────────────────┘  └──────────────────────────┘   │
│                                                                              │
│  Sources: RDBMS, SaaS APIs, Files (ADLS/S3), IoT/Kafka streams             │
└──────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│                     CROSS-CUTTING CONCERNS                                   │
│                                                                              │
│  ┌───────────┐ ┌──────────────┐ ┌──────────────┐ ┌───────────────────────┐ │
│  │ Entra ID  │ │ Git / CI-CD  │ │ Observability│ │ FinOps / Capacity Mgmt│ │
│  │ RBAC+RLS  │ │ (ADO / GH)   │ │ (Metrics App │ │ (Capacity Metrics,    │ │
│  │ CLS       │ │ Deployment   │ │  Purview,    │ │  Tags, Chargebacks)   │ │
│  │ Labels    │ │ Pipelines    │ │  Great Exp.) │ │                       │ │
│  └───────────┘ └──────────────┘ └──────────────┘ └───────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Logical Layers

### 4.1 Ingestion

| Pattern | Technology | Use Case |
|---------|-----------|----------|
| Batch (files / tables) | Data Pipelines (Copy Activity) | Flat files, RDBMS full/incremental loads |
| Batch (transforming) | Dataflow Gen2 | Light mashup transforms on ingestion |
| CDC / Mirroring | Fabric Mirroring | Low-latency replication from Azure SQL, Cosmos DB, Snowflake |
| Streaming | Eventstreams → KQL Database | IoT, clickstream, operational telemetry |

### 4.2 Storage (OneLake)

- **Bronze**: Raw ingested data, append-only, partitioned by ingestion date. Schema-on-read.
- **Silver**: Cleaned, deduplicated, schema-enforced (Delta schema evolution). SCD Type 2 for dimensions.
- **Gold**: Business-aligned, star-schema or One Big Table models ready for consumption.

All layers use **Delta Lake** format. Shortcuts expose external data (ADLS Gen2, S3) without copying.

### 4.3 Transformation

| Engine | Scope |
|--------|-------|
| Spark Notebooks / Spark Jobs | Heavy ETL, ML feature engineering, Bronze→Silver |
| dbt-fabric (dbt-core adapter) | SQL-first transforms, Silver→Gold, testing, docs |
| SQL Stored Procedures (Warehouse) | Gold materialization inside DWH |

### 4.4 Serving

| Workload | Engine | Security Model |
|----------|--------|----------------|
| Self-service BI | Semantic Model (DirectLake) over Lakehouse Gold | RLS / OLS via model roles, Entra ID groups |
| Governed BI / Enterprise Reporting | Semantic Model (DirectLake) over Warehouse Gold | RLS / CLS at Warehouse + model level |
| Ad-hoc SQL | SQL Analytics Endpoint (Lakehouse) or Warehouse | T-SQL RBAC, CLS via GRANT/DENY on columns |
| Real-Time Dashboards | KQL Database + RTI Dashboards | KQL row-level security policies |
| External / API consumption | Lakehouse SQL endpoint via Fabric REST API / ODBC | Entra ID service principals, scoped permissions |

### 4.5 Real-Time Intelligence (RTI)

```
Event Hub / Kafka  ──►  Eventstream  ──►  KQL Database (hot store)
                                              │
                                              ├──► Real-Time Dashboard
                                              ├──► Activator (alerts)
                                              └──► OneLake availability (Delta shortcut)
```

- **Hot path**: Eventstream → KQL DB → RT Dashboard / Activator alerts.
- **Warm/Cold convergence**: KQL database data available in OneLake as Delta via one-lake-availability, queryable by Spark and SQL endpoints.
- **Retention**: configurable hot-cache (in-memory) vs. cold-storage tiering inside KQL DB.

---

## 5. Key Architectural Decisions

### 5.1 Ingestion Strategy

**Decision**: Use Data Pipelines for batch, Mirroring for CDC, Eventstreams for streaming.  
**Rationale**: Fabric-native connectors minimize operational overhead. Mirroring provides near real-time CDC without managing Debezium/Kafka Connect.  
**Portability note**: Ingestion logic should remain stateless and declarative (parameterized JSON / YAML configs) so it can be reproduced outside Fabric if needed.

### 5.2 Storage Format & Partitioning

**Decision**: Delta Lake everywhere. Partition Bronze by `__ingestion_date`, Silver by natural business keys (e.g., `region`, `date`), Gold minimally partitioned (Z-order preferred).  
**Rationale**: Delta supports ACID, time-travel, schema evolution, and is open-source (no lock-in). V-Order optimization is Fabric-specific but transparent to readers.

### 5.3 Lakehouse vs. Warehouse vs. Both

**Decision**: **Lakehouse** as the core analytical store (Bronze/Silver/Gold). **Warehouse** for governed Gold models requiring T-SQL CLS/RLS, complex stored procedures, or cross-database queries.  
**Rationale**: Lakehouse + DirectLake covers 80% of use cases with lower CU cost. Warehouse adds SQL-centric governance for regulated domains.

### 5.4 Semantic Model Mode

**Decision**: **DirectLake** as the default; Import mode only as a fallback when DAX calculations exceed DirectLake compatibility.  
**Rationale**: DirectLake reads directly from Delta files — no data duplication, near-instant refresh, reduced capacity consumption vs. Import.

### 5.5 Transformation Engine

**Decision**: Spark for heavy data engineering (Bronze→Silver); **dbt-fabric** for SQL-first Silver→Gold; SQL stored procs for DWH-internal materialization.  
**Rationale**: dbt brings testing, lineage, documentation, and is vendor-neutral SQL. Spark handles schema complexity, ML pipelines, and non-SQL workloads.

### 5.6 Multi-Environment Strategy

**Decision**: 3 Fabric workspaces per domain — `<domain>-dev`, `<domain>-test`, `<domain>-prod` — backed by separate capacities (dev/test: F2–F4, prod: F64+). Git branch-per-environment model.  
**Rationale**: Workspace isolation provides security boundary. Separate capacities prevent dev workloads from starving prod.

### 5.7 Git & CI/CD

**Decision**: Fabric Git integration (Azure DevOps or GitHub) for artifact versioning. Fabric Deployment Pipelines or custom CI/CD (REST API-driven) for promotion between stages.  
**Rationale**: Git integration covers notebooks, pipelines, semantic models, warehouse DDL. Deployment Pipelines provide built-in diff/approval. Custom REST API scripts cover gaps (e.g., KQL artifacts, environment variables).

### 5.8 Security Model

| Layer | Mechanism |
|-------|-----------|
| Authentication | Entra ID (users + service principals) |
| Workspace access | Workspace roles (Admin, Member, Contributor, Viewer) mapped to Entra ID security groups |
| Data access (Lakehouse) | OneLake RBAC (folder-level), SQL endpoint GRANT/DENY |
| Data access (Warehouse) | T-SQL RBAC, RLS (security predicates), CLS (GRANT/DENY on columns) |
| Data access (Semantic Model) | DAX RLS roles, OLS for column masking |
| Data access (KQL DB) | KQL row_level_security policy |
| Sensitivity | Microsoft Purview sensitivity labels propagated through lineage |
| Network | Managed private endpoints for external data sources; Fabric tenant-level private link (if GA) |

### 5.9 Observability

| Signal | Source | Dashboard |
|--------|--------|-----------|
| Capacity utilization (CU-seconds) | Fabric Capacity Metrics App | FinOps / Platform Ops |
| Pipeline run status, duration | Fabric Monitoring Hub + Log Analytics (Diagnostic Settings) | Data Ops |
| Data quality | Great Expectations / dbt tests | Data Quality |
| Data lineage | Microsoft Purview (Fabric auto-lineage) | Governance |
| Query performance | DMVs (Warehouse), Spark UI (Lakehouse), KQL .show queries | Performance |

### 5.10 FinOps

**Decision**: Tag every workspace and artifact with `cost-center`, `domain`, `environment`. Export capacity metrics to a Lakehouse for historical analysis. Set capacity throttling rules and alerting thresholds (>70% sustained).  
**Rationale**: Fabric's consumption-based pricing requires proactive showback/chargeback. Without it, costs become opaque and unmanageable.

---

## 6. Trade-offs & Risks

### 6.1 Trade-offs

| Decision | Benefit | Trade-off |
|----------|---------|-----------|
| Fabric-native ingestion (Pipelines, Mirroring) | Low ops overhead, deep OneLake integration | Less portable than Apache Airflow + Spark; connector ecosystem smaller than ADF |
| Delta Lake everywhere | Open format, ACID, time-travel | V-Order (Fabric optimized) is proprietary perf optimization; some Spark behavior differences vs. OSS Delta |
| DirectLake semantic models | No data duplication, fast refresh | Not all DAX patterns supported; falls back to Direct Query (slower) on unsupported operations |
| Lakehouse + Warehouse coexistence | Flexibility to use best engine per use case | Increases surface area: two security models, two query engines to govern |
| dbt-fabric for transforms | Portable SQL, built-in testing/docs | dbt-fabric adapter maturity is behind dbt-snowflake/dbt-bigquery; limited Fabric-specific optimization |
| Workspace-per-environment | Strong isolation, clear RBAC | Artifact drift risk if Git sync discipline is not enforced; workspace proliferation at scale |
| KQL DB for streaming | Sub-second query on hot data, native Fabric integration | KQL is a niche query language; team upskilling needed; RTI workload is separately billed |

### 6.2 Risks

| # | Risk | Likelihood | Impact | Mitigation |
|---|------|-----------|--------|------------|
| R1 | **Fabric Git integration gaps** — not all artifact types are supported (e.g., Eventstreams, Activator rules) | High | Medium | Maintain a script-based deployment layer (REST API) for unsupported artifacts; re-evaluate each Fabric release |
| R2 | **DirectLake fallback to DirectQuery** — complex DAX silently degrades performance | Medium | High | Enforce DAX coding standards; monitor `DirectLake-to-DQ fallback` metric; pre-validate models in test |
| R3 | **Capacity throttling under load** — CU overcommit causes request delays across all workloads in a capacity | Medium | High | Separate capacities per criticality tier; autoscale (if available) or burst capacity; FinOps alerting |
| R4 | **Mirroring latency spikes** — CDC from source RDBMS may lag under source load | Medium | Medium | Monitor mirroring latency; define SLAs; fall back to scheduled pipeline if SLA breached |
| R5 | **dbt-fabric adapter instability** — breaking changes on adapter upgrades | Medium | Medium | Pin adapter version; integration-test dbt models in CI; maintain a rollback strategy |
| R6 | **Vendor lock-in creep** — teams adopt Fabric-proprietary features without abstraction | Medium | High | Architecture review gate; document approved vs. cautious features; wrap Fabric APIs in thin adapters |
| R7 | **RTI cost unpredictability** — streaming workloads consume CU at variable rates | Medium | Medium | Set per-Eventstream throughput limits; monitor CU per event; cap ingestion rate |
| R8 | **Data exfiltration via OneLake shortcuts** — misconfigured shortcuts expose data cross-workspace | Low | High | Enforce OneLake RBAC; audit shortcut creation via Purview; restrict shortcut creation to platform admins |
| R9 | **Multi-tenant capacity noisy neighbors** — shared capacity across domains | Medium | High | Allocate dedicated capacities per Tier-1 domain; use capacity reservation for prod |
| R10 | **Skill gap** — teams unfamiliar with KQL, DAX DirectLake constraints, Fabric DevOps | High | Medium | Training plan, internal enablement guild, architecture decision records as living docs |

---

## 7. Architecture Decision Records (ADR)

The following ADRs should be authored, reviewed, and approved before build begins. Each ADR follows the format: **Title / Status / Context / Decision / Consequences**.

### ADR Index

| ADR | Title | Status | Summary |
|-----|-------|--------|---------|
| ADR-001 | Storage format and layering strategy | Proposed | Delta Lake Medallion (Bronze/Silver/Gold) in OneLake |
| ADR-002 | Lakehouse vs. Warehouse workload split | Proposed | Lakehouse as primary; Warehouse for SQL-governed Gold models |
| ADR-003 | Ingestion pattern selection | Proposed | Pipelines (batch), Mirroring (CDC), Eventstreams (streaming) |
| ADR-004 | Transformation engine and orchestration | Proposed | Spark + dbt-fabric + SQL stored procs; Fabric Pipelines as orchestrator |
| ADR-005 | Semantic model mode (DirectLake policy) | Proposed | DirectLake default; Import only with architectural exception |
| ADR-006 | Multi-environment and Git branching strategy | Proposed | Workspace-per-env, Git integration, branch-per-stage |
| ADR-007 | Security model (RLS, CLS, RBAC) | Proposed | Layered security: Entra groups → workspace roles → T-SQL/DAX RLS/CLS |
| ADR-008 | Real-Time Intelligence architecture | Proposed | Eventstreams → KQL DB → RT Dashboard; Activator for alerts; OneLake convergence |
| ADR-009 | Observability and monitoring strategy | Proposed | Capacity Metrics App + Log Analytics + Purview + dbt tests |
| ADR-010 | FinOps and capacity management | Proposed | Tag-based chargeback, capacity-per-tier, alerting thresholds |
| ADR-011 | Portability and lock-in mitigation | Proposed | Open formats, SQL/Spark standard dialects, thin abstraction over Fabric APIs |

---

### ADR-001 — Storage Format and Layering Strategy

**Status**: Proposed  
**Context**: The platform must store data from dozens of source systems in a consistent, queryable, and portable format. Teams need ACID guarantees, schema evolution, and time-travel capabilities.  
**Decision**: Adopt Delta Lake as the sole storage format across all layers (Bronze, Silver, Gold) in OneLake. Partition Bronze by ingestion date; Silver by business key; Gold by Z-order optimization (minimal physical partitions).  
**Consequences**:
- (+) Open format — data remains readable by any Spark/Parquet-compatible engine.
- (+) ACID transactions, time-travel, and schema evolution out of the box.
- (+) V-Order (Fabric) provides transparent read optimization.
- (−) V-Order is a Fabric proprietary optimization — files remain Parquet-compatible but read perf may differ outside Fabric.
- (−) Teams must learn Delta-specific operations (OPTIMIZE, VACUUM, Z-ORDER).

---

### ADR-002 — Lakehouse vs. Warehouse Workload Split

**Status**: Proposed  
**Context**: Fabric offers two analytical storage engines. Both store data in OneLake but expose different interfaces and security models.  
**Decision**: Lakehouse is the default compute engine for Bronze/Silver/Gold. Warehouse is used when: (a) T-SQL column-level security is required, (b) complex cross-database SQL joins are needed, or (c) the consuming team's skill set is SQL-only.  
**Consequences**:
- (+) Reduces duplication — most data lives in Lakehouse Delta tables.
- (+) DirectLake works best with Lakehouse Gold tables.
- (−) Two security models to govern (Lakehouse OneLake RBAC vs. Warehouse T-SQL RBAC).
- (−) Warehouse has its own managed storage — data referenced via shortcuts to avoid copy.

---

### ADR-003 — Ingestion Pattern Selection

**Status**: Proposed  
**Context**: Source systems include relational databases (SQL Server, PostgreSQL), SaaS APIs, flat files, and streaming endpoints (Kafka, Event Hub).  
**Decision**: (1) Data Pipelines (Copy Activity) for batch/file ingestion. (2) Fabric Mirroring for near-real-time CDC from supported RDBMS. (3) Eventstreams for streaming ingestion into KQL databases.  
**Consequences**:
- (+) Fabric-native tools reduce infrastructure management.
- (−) Mirroring supports a limited set of sources (Azure SQL, Cosmos DB, Snowflake as of today).
- (−) For unsupported CDC sources, a fallback (e.g., Debezium → Event Hub → Eventstream) is needed.
- (−) Ingestion logic is harder to port outside Fabric than Airflow/Spark-based pipelines.

---

### ADR-004 — Transformation Engine and Orchestration

**Status**: Proposed  
**Context**: Transformations range from heavy schema normalization to light business rule application. The team includes both data engineers (Python/Spark) and analytics engineers (SQL).  
**Decision**: Spark notebooks for Bronze→Silver (schema enforcement, dedup, SCD). dbt-fabric for Silver→Gold (SQL-first modeling, testing, documentation). SQL stored procedures for DWH-internal Gold transformations. Fabric Pipelines orchestrate all.  
**Consequences**:
- (+) Best-of-breed per skill set; dbt provides testing + docs + lineage.
- (+) dbt SQL models are portable to other warehouses if needed.
- (−) dbt-fabric adapter is less mature than other dbt adapters.
- (−) Orchestration is Fabric-native (not Airflow) — less portable, but integrated.

---

### ADR-005 — Semantic Model Mode (DirectLake Policy)

**Status**: Proposed  
**Context**: Power BI semantic models can operate in Import, DirectQuery, or DirectLake mode. DirectLake avoids data duplication and refresh overhead.  
**Decision**: DirectLake is the default mode for all new semantic models. Import mode requires a documented architectural exception. DirectQuery is used only for real-time operational reporting.  
**Consequences**:
- (+) No data duplication; near-instant refresh; lower CU consumption.
- (−) Not all DAX patterns supported — fallback to DirectQuery hurts performance.
- (−) Requires Gold tables to be optimally structured (flat/star schema, limited column count).

---

### ADR-006 — Multi-Environment and Git Branching Strategy

**Status**: Proposed  
**Context**: Enterprise change management requires separate dev, test, and prod environments with controlled promotion.  
**Decision**: One Fabric workspace per domain per environment (e.g., `sales-dev`, `sales-test`, `sales-prod`). Each workspace linked to a Git branch (`develop`, `release/*`, `main`). Deployment via Fabric Deployment Pipelines or custom REST API scripts. Dev/test on smaller capacity (F2–F4); prod on dedicated capacity (F64+).  
**Consequences**:
- (+) Clear isolation; RBAC per environment; capacity separation.
- (+) Git provides audit trail and rollback.
- (−) Not all Fabric artifacts support Git integration — supplementary scripts needed.
- (−) Workspace proliferation (3× per domain) requires naming conventions and automation.

---

### ADR-007 — Security Model

**Status**: Proposed  
**Context**: Regulated data requires fine-grained access control at row and column level, with auditability.  
**Decision**: Layered security model — Entra ID groups mapped to workspace roles; T-SQL RLS/CLS on Warehouse; DAX RLS/OLS on semantic models; KQL row-level security on RTI. Purview sensitivity labels propagated through lineage.  
**Consequences**:
- (+) Defense in depth — multiple enforcement points.
- (+) Centralized identity via Entra ID.
- (−) Security rules must be kept in sync across layers (Warehouse T-SQL + DAX model roles).
- (−) Operational complexity; requires security-as-code (RLS definitions in Git).

---

### ADR-008 — Real-Time Intelligence Architecture

**Status**: Proposed  
**Context**: Use cases include IoT telemetry dashboards, fraud detection alerts, and real-time KPIs.  
**Decision**: Eventstreams ingests from Event Hub / Kafka. KQL Database serves as the hot analytical store. Real-Time Dashboards provide sub-second visualization. Activator triggers alerts on threshold conditions. OneLake availability exposes KQL data as Delta for batch convergence.  
**Consequences**:
- (+) Unified platform — streaming and batch converge in OneLake.
- (+) Sub-second analytics on hot data without external streaming infra.
- (−) KQL is a specialized query language — team enablement required.
- (−) RTI CU consumption can be unpredictable with variable stream volumes.

---

### ADR-009 — Observability and Monitoring Strategy

**Status**: Proposed  
**Context**: Platform operations, data quality, and cost management require comprehensive observability.  
**Decision**: (1) Fabric Capacity Metrics App for CU monitoring. (2) Diagnostic Settings → Log Analytics for pipeline/query logs. (3) Purview for lineage and classification. (4) dbt tests + Great Expectations for data quality. (5) Custom Lakehouse for historical metrics aggregation.  
**Consequences**:
- (+) Full-stack observability from infrastructure to data quality.
- (+) Historical metrics in Lakehouse enable trend analysis.
- (−) Fabric's native monitoring is evolving — some gaps require custom solutions.
- (−) Log Analytics ingestion has its own cost (Azure Monitor pricing).

---

### ADR-010 — FinOps and Capacity Management

**Status**: Proposed  
**Context**: Fabric uses a capacity-based consumption model (CU-seconds). Without controls, costs are opaque.  
**Decision**: (1) Dedicated capacities per criticality tier (Tier-1 prod: reserved, Tier-2: shared). (2) Tag all workspaces with `cost-center`, `domain`, `environment`. (3) Export Capacity Metrics to Lakehouse for chargeback reporting. (4) Set alerting thresholds at 70% sustained utilization. (5) Review capacity sizing quarterly.  
**Consequences**:
- (+) Transparent cost allocation; prevents surprise bills.
- (+) Enables data-driven capacity right-sizing.
- (−) Capacity reservation has minimum commitment; overprovisioning wastes budget.
- (−) FinOps tooling requires initial investment (dashboards, export pipelines).

---

### ADR-011 — Portability and Lock-in Mitigation

**Status**: Proposed  
**Context**: Strategic requirement to minimize vendor lock-in outside the Fabric platform commitment.  
**Decision**: (1) Delta Lake (open format) for all storage. (2) Standard SQL (ANSI) and PySpark for transforms — avoid Fabric-proprietary functions. (3) dbt as the SQL transformation layer (portable adapter model). (4) Wrap Fabric REST APIs in a thin client library. (5) Document which features are "Fabric-only" vs. "portable" in an approved feature registry.  
**Consequences**:
- (+) Data portable at any time (Delta files are Parquet-compatible).
- (+) dbt models run on other warehouses with adapter swap.
- (−) Cannot leverage some Fabric-specific optimizations (e.g., V-Order write hints, proprietary connectors) without accepting lock-in.
- (−) Abstraction layers add development overhead.

---

## 8. Next Steps

| # | Action | Owner | Target |
|---|--------|-------|--------|
| 1 | **Review and approve this design document** | Architecture Board | Sprint 0 |
| 2 | **Finalize and sign off all ADRs** | Architecture Board + Domain Leads | Sprint 0 |
| 3 | **Provision Fabric capacities and workspaces** (dev/test/prod) | Platform Team | Sprint 1 |
| 4 | **Set up Git integration and CI/CD pipelines** | DevOps + Platform Team | Sprint 1 |
| 5 | **Implement Bronze ingestion for pilot domain** | Data Engineering | Sprint 2 |
| 6 | **Build Silver/Gold transforms (Spark + dbt)** | Data Engineering + Analytics Eng. | Sprint 3 |
| 7 | **Deploy semantic models (DirectLake) + RLS** | BI Team | Sprint 4 |
| 8 | **Stand up RTI pipeline for first streaming use case** | Data Engineering | Sprint 4 |
| 9 | **Deploy observability and FinOps dashboards** | Platform Team | Sprint 2 (parallel) |
| 10 | **Conduct security review (RLS/CLS, Purview labels)** | Security + Platform Team | Sprint 4 |
| 11 | **Run load test on prod capacity** | Platform Team + QA | Sprint 5 |
| 12 | **Go-live first domain** | All | Sprint 6 |

---

*End of document — awaiting architecture board review.*
