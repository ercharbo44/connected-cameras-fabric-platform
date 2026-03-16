# Activator Rules — Connected Cameras

## Overview

Fabric **Activator** triggers automated actions when conditions are met in real-time data. These rules are defined on KQL queries or Real-Time Dashboard tiles.

> **Note**: Activator rules cannot currently be versioned in Git. This document serves as the source of truth. Recreate rules manually in each environment.

---

## Rule 1: Mass Offline Alert

| Property | Value |
|----------|-------|
| Name | `Mass Offline — Site Level` |
| Description | Alert when ≥5 cameras go offline at the same site within 5 minutes |
| Source | KQL Database → `CameraEvents` |
| Condition Query | See below |
| Action | Email to `ops-team@contoso.com` + Teams channel notification |
| Cooldown | 15 minutes (avoid alert storms) |

```kql
CameraEvents
| where Timestamp > ago(5m)
| where EventType == "Offline"
| summarize OfflineCount = dcount(CameraId) by SiteId, CustomerId
| where OfflineCount >= 5
```

---

## Rule 2: Tamper Detected

| Property | Value |
|----------|-------|
| Name | `Tamper Detected — Immediate` |
| Description | Alert on any TamperDetected event |
| Source | KQL Database → `CameraEvents` |
| Condition | `EventType == "TamperDetected"` |
| Action | Email to `security-team@contoso.com` + Push notification |
| Cooldown | 5 minutes per camera |

```kql
CameraEvents
| where Timestamp > ago(1m)
| where EventType == "TamperDetected"
| project Timestamp, CameraId, SiteId, CustomerId, Severity, Metadata
```

---

## Rule 3: Anomaly Spike

| Property | Value |
|----------|-------|
| Name | `Event Spike — Site Level` |
| Description | Alert when a site shows 5× its baseline event rate |
| Source | Dashboard tile "Anomaly Spikes" (Tile 6) |
| Condition | `Ratio > 5.0` |
| Action | Email to `ops-team@contoso.com` |
| Cooldown | 30 minutes per site |

---

## Setup Steps

1. From the Real-Time Dashboard, click on the desired tile → **Set alert**
2. Or create from the workspace: **+ New** → **Activator**
3. Define the condition, action, and cooldown as specified above
4. Test by running the streaming simulator with elevated event rates
