# ReviewerOps — AI Quality Review Platform

ReviewerOps calibrates human judgments on AI customer-support responses. It captures evidence and rationale, measures agreement, routes disagreements for adjudication, and preserves an auditable history.

## Core workflows

1. Configure a workspace, synthetic/redacted cases, and immutable policy and rubric versions.
2. Launch campaigns with reviewer overlap and blind-review rules.
3. Review accuracy, policy compliance, grounding, clarity, and language with evidence spans and rationale.
4. Calibrate reviewers against hidden gold cases.
5. Adjudicate disagreements while preserving original reviews.
6. Report agreement, calibration, drift, throughput, and overturn rates by language, category, model/prompt, and policy version.

## MVP architecture

```text
React + TypeScript → FastAPI → PostgreSQL
                         ├─ background jobs for imports and reports
                         ├─ append-only audit events
                         └─ object storage for large artifacts (later)
```

Review submission and audit writes use transactions. Tenant scope is required on every query. Blinded campaigns hide model identity. Submitted reviews and published rubric/policy versions are immutable.

## Data model

- Workspace and Membership: tenant boundary, roles, access.
- Project, Dataset, Case: initiatives and reviewable material.
- PolicyVersion and RubricVersion: immutable context and scoring anchors.
- Campaign and Assignment: protocol snapshot, reviewer allocation, blind conditions.
- Review and CriterionRating: immutable decision, evidence, rationale, confidence, timestamps.
- Adjudication: lead decision linked to source reviews.
- AuditEvent: actor, action, entity, timestamp, change summary.

## Quality metrics

Report exact and per-criterion agreement; Cohen’s kappa for two raters; Fleiss’ kappa when assumptions fit; weighted agreement for ordinal ratings; gold-case accuracy; calibration; disagreement; overturns; and latency. Show sample sizes and uncertainty. Do not rank reviewers on tiny samples or collapse language/task differences into one score.

## Security and privacy

Use deny-by-default RBAC and enforce workspace isolation on every route. Keep synthetic fixtures in development, redact imported personal data, avoid logging full customer messages, audit exports and privileged actions, and define retention before using real data.

## One-week build plan

- **Day 1:** Monorepo, local environment, PostgreSQL Compose, migrations, synthetic seeds.
- **Day 2:** Authentication, workspace membership, RBAC, tenant-isolation tests.
- **Day 3:** Dataset import validation plus versioned policy/rubric authoring.
- **Day 4:** Campaign setup and reviewer assignments.
- **Day 5:** Evidence-backed review submission and immutable audit events.
- **Day 6:** Overlapping reviews, disagreement queue, adjudication.
- **Day 7:** Calibration metrics, dashboard, CI, privacy review, demo docs.

## Definition of done

A lead can create a workspace, publish rubric/policy versions, import synthetic cases, launch overlapping blind reviews, collect evidence-backed judgments, adjudicate disagreements, and inspect agreement/calibration metrics. Every route is workspace-scoped and every consequential change is auditable.

## Local development

Commands and scaffold details will be documented with the initial implementation. Do not use production customer data in development.
