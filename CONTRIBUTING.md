# Contributing Guide

## Getting Started

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd FabricRoadshow
   ```

2. **Install pre-commit hooks**
   ```bash
   pip install pre-commit
   pre-commit install
   ```

3. **Set up Terraform** (for IaC work)
   ```bash
   cd infra/terraform
   terraform init -backend=false   # local dev, no remote state
   terraform validate
   ```

4. **Set up dbt** (for transformation work)
   ```bash
   pip install dbt-fabric
   cp transform/dbt/profiles.yml.example ~/.dbt/profiles.yml
   # Edit ~/.dbt/profiles.yml with your dev workspace endpoint
   cd transform/dbt
   dbt deps
   dbt compile --target dev
   ```

## Branching Strategy

| Branch | Purpose | Deploys To |
|--------|---------|------------|
| `feature/*` | New work | — (PR to `develop`) |
| `develop` | Integration | dev workspaces |
| `release/*` | Stabilization | test workspaces |
| `main` | Production | prod workspaces |
| `hotfix/*` | Emergency fixes | (PR to `main`, back-port to `develop`) |

## Pull Request Checklist

- [ ] Code follows project conventions
- [ ] Pre-commit hooks pass locally
- [ ] dbt models have tests defined (`_models.yml`)
- [ ] Terraform changes include updated `tfvars` for all environments
- [ ] No secrets or credentials in the diff
- [ ] ADR created/updated if an architectural decision is involved
- [ ] Documentation updated if behaviour changes

## Code Ownership

| Path | Owner |
|------|-------|
| `infra/` | Platform Team |
| `transform/dbt/` | Analytics Engineering |
| `transform/notebooks/` | Data Engineering |
| `fabric/` | Platform Team |
| `docs/architecture/` | Architecture Board |
| `.github/workflows/` | DevOps + Platform Team |
