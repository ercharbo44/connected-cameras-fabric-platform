# ADR-103 — RTI for Real-Time Camera Monitoring

**Status**: Accepted  
**Date**: 2026-03-16

## Context

Operations teams need sub-second visibility into camera events: events per minute, anomaly spikes, offline cameras, and alerting on critical conditions (tamper, mass offline).

## Decision

Use **Fabric Real-Time Intelligence (RTI)**:
- **Eventstream** for ingestion from Event Hub / Kafka
- **Eventhouse + KQL Database** for hot analytical storage
- **Real-Time Dashboard** for operations monitoring
- **Activator** (optional) for automated alerting

## Consequences

- (+) Sub-second query latency on streaming data
- (+) Native Fabric integration — no external streaming infrastructure
- (+) KQL is purpose-built for time-series analytics and anomaly detection
- (+) OneLake availability bridges RTI data into the batch Lakehouse path
- (−) KQL is a specialized language — team upskilling required
- (−) RTI CU consumption scales with ingestion volume — costs can be variable
- (−) Some RTI artifacts (Eventstream, Activator) have limited Git integration
