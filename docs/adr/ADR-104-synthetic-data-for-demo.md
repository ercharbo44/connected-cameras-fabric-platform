# ADR-104 — Synthetic Data for Demo and Testing

**Status**: Accepted  
**Date**: 2026-03-16

## Context

The platform must be demonstrable without customer data. Developers and testers need realistic datasets that exercise all code paths (all event types, edge cases, multiple sites/customers).

## Decision

Provide a **Python-based synthetic data generator** that produces:
1. Batch reference data (cameras, sites, customers) as CSV files
2. Batch historical events as Parquet files for Lakehouse Bronze ingestion
3. A streaming simulator that emits JSON-lines camera events to stdout (pipeable to Event Hub or local file for RTI testing)

## Consequences

- (+) Zero dependency on production data — safe for demos and CI
- (+) Controllable parameters (date range, event volume, anomaly frequency)
- (+) Enables end-to-end testing of all pipeline stages
- (−) Synthetic distributions may not match production patterns exactly
- (−) Generator code must be maintained alongside schema changes
