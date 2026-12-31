# ReviewerOps — AI Quality Review Platform

ReviewerOps calibrates human judgments on AI customer-support responses. It captures evidence and rationale, measures reviewer agreement, routes disagreements for adjudication, and preserves an auditable history.

## Current implementation

This first sprint establishes the project foundation:

- FastAPI service with workspace, project, and case endpoints.
- PostgreSQL local development service and SQLAlchemy models.
- Alembic initial migration.
- Idempotent synthetic seed cases in English, Hindi, and Hinglish.
- Workspace-scoped project/case queries, including cross-workspace project rejection.

The UI, authentication, rubric versioning, reviewer assignment, adjudication, and calibration reports are not implemented yet. The API currently has no authentication and is for local development only. Do not deploy it or put customer data in it.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
docker compose up -d db
alembic upgrade head
python -m scripts.seed
uvicorn app.main:app --reload
```

API docs are at `http://127.0.0.1:8000/docs`; health is `GET /health`. PostgreSQL is exposed on local port `5433`. The checked-in database password is only for local development. Configure a secret-managed password before deployment.

## API slice

- `GET /api/workspaces`
- `POST /api/workspaces` — `{ "name": "Support QA" }`
- `GET /api/workspaces/{workspace_id}/projects`
- `POST /api/workspaces/{workspace_id}/projects` — `{ "name": "Returns", "description": "..." }`
- `GET /api/workspaces/{workspace_id}/projects/{project_id}/cases`
- `POST /api/workspaces/{workspace_id}/projects/{project_id}/cases` — requires title, language, category, prompt, candidate response, and expected behavior.

## Product workflows

1. Configure a workspace, datasets, and immutable policy/rubric versions.
2. Launch campaigns with reviewer overlap and blind-review rules.
3. Review accuracy, policy compliance, grounding, clarity, and language with evidence spans and rationale.
4. Calibrate reviewers against hidden gold cases.
5. Adjudicate disagreements while preserving original reviews.
6. Report agreement, calibration, drift, throughput, and overturn rates by language, category, model/prompt, and policy version.

## Architecture direction

```text
React + TypeScript → FastAPI → PostgreSQL
                         ├─ background jobs for imports and reports
                         ├─ append-only audit events
                         └─ object storage for large artifacts (later)
```

Submitted reviews and published rubric/policy versions should be immutable. Review submission and audit writes should use transactions. Blinded campaigns must hide model identity. All production queries must enforce tenant scope through authenticated membership, not caller-supplied IDs alone.

## Quality and privacy requirements

Report exact and per-criterion agreement, Cohen's kappa for two raters, Fleiss' kappa when assumptions fit, weighted agreement for ordinal scores, gold-case accuracy, calibration, disagreement, overturns, and latency. Show sample sizes and uncertainty. Do not rank reviewers on tiny samples or collapse language/task differences into one score.

Use deny-by-default RBAC and enforce workspace isolation on every route. Keep synthetic fixtures in development, redact imported personal data, avoid logging full customer messages, audit exports and privileged actions, and define retention before using real data.

## Next week plan

1. Add authenticated identities, workspace memberships, role checks, and a documented local auth mode; require membership for every workspace route.
2. Add integration tests for authentication, tenant isolation, duplicate project names, and case CRUD; add CI to run them.
3. Add versioned rubric and policy models with create/publish/read APIs and immutable published snapshots.
4. Add JSONL/CSV import preview, validation errors, duplicate detection, and transaction-safe import.
5. Add campaign and reviewer assignment models with configurable overlap and blind candidate IDs.
6. Add review submission with criterion ratings, evidence spans, rationale, confidence, and append-only audit events.
7. Add a minimal React/TypeScript client for workspace/project selection, case review, and an initial agreement dashboard; document deployment and security limitations.
