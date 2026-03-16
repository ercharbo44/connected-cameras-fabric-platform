# ADR-101 — Lakehouse as Primary Batch Store

**Status**: Accepted  
**Date**: 2026-03-16

## Context

The platform needs a batch analytical store supporting Medallion layering (Bronze/Silver/Gold), Spark-based transformations, and DirectLake semantic models. Options: Lakehouse alone, Warehouse alone, or both.

## Decision

Use **Lakehouse** as the primary batch store for all three medallion layers. Data is stored in Delta Lake format in OneLake. Spark notebooks handle Bronze→Silver→Gold transforms.

## Consequences

- (+) Delta Lake is open format — portable, ACID, time-travel capable
- (+) DirectLake mode reads Delta files directly — no data duplication for BI
- (+) Spark handles complex transforms, schema enforcement, and SCD logic
- (−) SQL access is read-only via SQL Analytics Endpoint (no DML)
- (−) For advanced T-SQL security (CLS, complex RLS), a Warehouse is needed alongside
