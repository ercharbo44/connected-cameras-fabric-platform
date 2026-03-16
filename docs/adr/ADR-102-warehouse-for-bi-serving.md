# ADR-102 — Warehouse for BI Serving Layer

**Status**: Accepted  
**Date**: 2026-03-16

## Context

BI consumers need a star schema with dimension and fact tables, T-SQL RLS/CLS, and optimized query performance. The Lakehouse SQL Analytics Endpoint provides read-only SQL access but lacks DML and advanced security features.

## Decision

Deploy a **Fabric Warehouse** alongside the Lakehouse to serve as the curated BI serving layer. Star schema tables (`dim_*`, `fact_*`) are materialized in the Warehouse, loaded from Lakehouse Gold tables.

## Consequences

- (+) Full T-SQL DML support for incremental loads and merge operations
- (+) Column-level security and complex RLS via T-SQL security predicates
- (+) Familiar SQL interface for BI developers and analysts
- (−) Data is copied from Lakehouse Gold → Warehouse (slight duplication)
- (−) Two security models to govern (Lakehouse OneLake RBAC + Warehouse T-SQL RBAC)
- (−) Load scripts must be maintained and scheduled
