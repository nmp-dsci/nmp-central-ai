# nmp-central-ai

Shared services for the [nmp-dsci](https://github.com/nmp-dsci) AI portfolio: one MLflow
server (tracking, traces, prompt registry, model registry) backed by Postgres and
S3-compatible storage, running locally with Docker Compose and, in the same shape, as a
small demo on AWS. Later milestones add a central database, an LLM gateway with per-project
budgets, shared deploy modules and a project template.

It exists because every sibling project had grown its own MLflow on its own port
(5000 / 5500 / 5600 / 5601), its own database and its own copy of the deploy Terraform.
This repo is the platform-team answer: publish once, consume everywhere, version centrally.
Coding agents working in the sibling repos are first-class consumers: see
[PLATFORM.md](PLATFORM.md) and the `nmp-platform` skills in `.agents/skills/` (also packaged as a Claude Code plugin in `plugins/`).

## Quickstart

```bash
make up            # postgres + minio + mlflow + dbgate  ->  http://localhost:5000
make mlflow-init   # create every experiment in registry/projects.yaml, write .mlflow-ids.env
make db-init       # create every project database, role and extension in the registry, write .db-urls.env + .dbgate.env
make db-ui         # browse + query every project database in the browser (DbGate, http://127.0.0.1:5050)
make status        # health
make check         # prove each registered sibling logs to the server and its database lives here (no paid LLM calls)
make house-ui      # render each project's accent from registry ui.hue and gate it on WCAG AA
make install-house-ui        # copy the house UI into every project's .lavish/ (writes into siblings)
make install-agent-context   # portfolio-level AGENTS.md so agents see PLATFORM.md
```

Sibling projects need one thing for tracking, `MLFLOW_TRACKING_URI=http://localhost:5000`
(or `http://mlflow:5000` from inside a compose stack that joins the external network
`nmp-central`). OTLP exporters post to `/v1/traces` with `x-mlflow-experiment-id`. For a
database they need their block from `.db-urls.env` (`make db-urls`): one database per project
on the same Postgres, host `localhost:5432` / `postgres:5432`.

## Layout

| path | what |
|---|---|
| `docker-compose.yml` | postgres (pgvector/pg16, one database per project), minio, mlflow 3.16, dbgate (DB UI) — the local platform |
| `services/mlflow/` | the pinned server image |
| `registry/projects.yaml` | the project map: experiments, databases (name, roles, extensions, URL vars), smoke commands |
| `scripts/` | `mlflow_init.py` (experiments + ids), `db_init.py` (roles, databases, extensions, URLs), `check_projects.py` + `check_databases.py` (verifiers), `otlp_smoke.py` |
| `PLATFORM.md` | the contract every agent and person reads |
| `agent/` | portfolio-level `AGENTS.md` (+ `CLAUDE.md` import) installed one directory up |
| `plugins/nmp-platform/` | skills plugin packaging: `platform-mlflow`, `platform-db`, `platform-onboard`, `platform-ui` skills, plus `feature-plan` (the portfolio plan standard, see `.lavish/s09`) |
| `docs/` | onboarding and runbooks |
| `infra/terraform/` | AWS demo stack (M2) |
| `ai_specs/` | plans of record (`s00_project_plan.md`, `s02_m3_central_db.md`, `s04_db_ui.md`) and build receipts |
| `.lavish/` | review artifacts |

## Milestones

M0 repo + local stack · M1 migrate ConvFinQA-agent, DABStep-loop, tau2-loop, data-qa-agent
(then transcript-rag-agent) · **M3 one Postgres, one database per project** (DataAgentBench,
data-qa-agent) · M2 AWS demo on one Graviton EC2 + RDS + S3 · M4 gateway, secrets, metrics,
MCP server · M5 deploy modules and template. Details and decisions:
[ai_specs/s00_project_plan.md](ai_specs/s00_project_plan.md), [ai_specs/s02_m3_central_db.md](ai_specs/s02_m3_central_db.md).

## Development

```bash
make setup && make lint && make test     # uv, ruff, mypy, pytest for the scripts
make plugin-validate                      # claude plugin validate
```

MIT licensed.
