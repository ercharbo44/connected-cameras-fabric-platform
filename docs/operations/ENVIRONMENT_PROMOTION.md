# Environment Promotion Guide

This document explains how changes move from **development** through **testing** to **production** on the Fabric data platform.

---

## Environments

| Environment | Fabric Capacity | Git Branch | Purpose |
|-------------|----------------|------------|---------|
| **dev** | F2 (shared) | `develop` | Active development, experimentation |
| **test** | F4 (shared) | `release/*` | Integration testing, UAT, validation |
| **prod** | F64 (dedicated) | `main` | Production workloads |

---

## Promotion Flow

```
  ┌─────────┐      PR + Review      ┌─────────┐     PR + Approval     ┌─────────┐
  │   DEV   │ ──────────────────►   │  TEST   │ ──────────────────►   │  PROD   │
  │         │                        │         │                        │         │
  │ develop │                        │release/*│                        │  main   │
  └─────────┘                        └─────────┘                        └─────────┘
       │                                  │                                  │
       ▼                                  ▼                                  ▼
  Fabric Git Sync                  Fabric Git Sync                   Fabric Git Sync
  (auto on push)                   (auto on push)                    (auto on push)
       │                                  │                                  │
       ▼                                  ▼                                  ▼
  sales-dev workspace           sales-test workspace             sales-prod workspace
  finance-dev workspace         finance-test workspace           finance-prod workspace
  operations-dev workspace      operations-test workspace        operations-prod workspace
```

---

## What Gets Promoted

### 1. Fabric Artifacts (via Git Integration)

These artifacts are versioned in Git and automatically synced to the target workspace when the branch is updated:

| Artifact Type | Git-Managed | Notes |
|---------------|:-----------:|-------|
| Spark Notebooks | ✅ | `transform/notebooks/` |
| Data Pipelines | ✅ | Synced from Fabric workspace Git |
| Semantic Models | ✅ | `.pbism` / definition files |
| Warehouse DDL | ✅ | Via dbt or SQL scripts |
| Lakehouse tables | ❌ | Data, not artifacts — not in Git |
| Eventstreams | ⚠️ | Partial support — supplement with REST API |
| Activator rules | ⚠️ | Partial support — supplement with REST API |

### 2. Infrastructure (via Terraform)

Infrastructure changes follow a separate promotion path:

```
terraform plan (PR)  →  terraform apply (dev)  →  terraform apply (test)  →  terraform apply (prod)
```

The GitHub Actions workflow `terraform.yml` handles this:
- **PR to `main`**: runs `terraform plan` and comments the diff on the PR
- **Merge to `main`**: runs `terraform apply` against dev (default)
- **Manual dispatch**: applies to any selected environment

### 3. dbt Models (via CI + Deployment Pipeline)

```
dbt compile (PR)  →  dbt run --target test  →  dbt run --target prod
```

The GitHub Actions workflow `dbt-ci.yml` runs lint and compile checks on every PR. Production deployment is triggered manually or via a deployment pipeline.

---

## Step-by-Step: Promoting a Change

### Feature Development → Dev

1. Create a feature branch from `develop`: `feature/add-customer-dim`
2. Make changes (notebooks, dbt models, pipeline configs)
3. Open a Pull Request to `develop`
4. Automated checks run:
   - Quality Gate (pre-commit, linting, docs)
   - dbt CI (compile, SQLFluff)
   - Terraform validate (if IaC changed)
5. Peer review approves the PR
6. Merge to `develop` → Fabric Git Sync updates dev workspaces

### Dev → Test

1. Create a release branch: `release/v1.2.0` from `develop`
2. Open a Pull Request from `release/v1.2.0` to `main` (for visibility)
3. Fabric Git Sync updates test workspaces (tied to `release/*`)
4. Run integration tests in test environment:
   - `dbt test --target ci`
   - Pipeline smoke tests
   - Semantic model validation (DirectLake, RLS checks)
5. QA / UAT team validates in test workspaces
6. If IaC changes are needed: `terraform apply -var-file=environments/test.tfvars`

### Test → Prod

1. After successful testing, the release PR to `main` is approved
2. **Requires**: at least 2 approvals (platform lead + domain lead)
3. Merge to `main` → Fabric Git Sync updates prod workspaces
4. If IaC changes: manually dispatch `terraform.yml` with `environment: prod`
5. If supplementary artifacts: manually dispatch `fabric-deploy.yml` with `environment: prod`
6. Post-deployment validation:
   - Check Fabric Monitoring Hub for errors
   - Validate data freshness in Gold layer
   - Confirm BI dashboards render correctly

---

## Rollback Procedures

### Fabric Artifacts

1. **Git revert**: revert the merge commit on `main` and push
2. Fabric Git Sync will restore the previous artifact state
3. If Git sync fails, manually restore from the Fabric workspace history

### Infrastructure

1. **Terraform**: `terraform plan` with the previous state to identify drift
2. `terraform apply` with the previous `tfvars` to restore
3. **Never** run `terraform destroy` on prod without explicit approval

### dbt Models

1. Revert the dbt model change in Git
2. Re-run `dbt run --target prod --full-refresh` for the affected models

### Emergency: Fabric-Side Hotfix

In critical situations where Git-based rollback is too slow:
1. Make the fix directly in the Fabric workspace (prod)
2. **Immediately** back-port the change to `main` via a hotfix PR
3. Document the incident and the hotfix in the PR description
4. This is an exception — all normal changes go through the standard flow

---

## Environment Configuration

Environment-specific settings are stored in:

| Type | Location | Format |
|------|----------|--------|
| Terraform variables | `infra/terraform/environments/{env}.tfvars` | HCL |
| Fabric workspace IDs | `fabric/config/{env}.yaml` | YAML |
| dbt target | `transform/dbt/profiles.yml` → target name | YAML |
| Pipeline parameters | Fabric Pipeline parameterization | JSON (in Fabric) |

Secrets (connection strings, SPN credentials) are stored in **Azure Key Vault**, never in Git.

---

## Required GitHub Settings

| Setting | Value |
|---------|-------|
| Branch protection on `main` | Require PR, 2 approvals, status checks pass |
| Branch protection on `develop` | Require PR, 1 approval, status checks pass |
| Required status checks | `quality-gate`, `terraform / validate`, `dbt-ci` |
| Environment protection (`prod`) | Required reviewers: platform lead + domain lead |
| Secrets | `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` per environment |
