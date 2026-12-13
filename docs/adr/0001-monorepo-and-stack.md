# ADR 0001: Monorepo Layout and Core Stack

- **Status:** Accepted
- **Date:** 2026-12-13

## Context
Relaydesk is an Apache-2.0, local-first AI teammate platform requiring a web UI, policy/approval API, durable background worker, isolated browser/desktop computer service, media pipeline, shared contracts, and provider/tool adapters.

## Decision
1. **Monorepo structure** with clear ownership boundaries:
   - `apps/web` — Next.js (App Router) + TypeScript UI, SSE client, artifact viewers.
   - `services/api` — FastAPI + Python REST/SSE API, auth, tenant/workspace scope, policy, approvals.
   - `services/worker` — Python worker for planning, delegation, scheduling, and recovery.
   - `services/computer` — Isolated browser/desktop runner (Playwright Chromium).
   - `services/media` — Transcription, synthesis, FFmpeg render jobs.
   - `packages/contracts` — OpenAPI, event schemas, shared JSON schemas.
   - `packages/providers`, `packages/tools` — Model provider adapters, tool registry, capability manifests.
   - `templates`, `workflows` — Editable job templates, synthetic fixtures, replay definitions.
   - `infra`, `migrations`, `tests`, `docs` — Compose/deployment, SQL migrations, regression suites, ADRs and evidence.
2. **Package management**:
   - `pnpm` workspaces for Node/TypeScript (`apps/web`, JS packages).
   - `uv` / `pyproject.toml` for Python services (`services/api`, `services/worker`, etc.) with pinned lockfiles.
3. **Containerization**:
   - Docker Compose (`compose.yml`) for local Linux development running `db` (PostgreSQL), `api`, `worker`, and `web`.

## Alternatives Considered
- **Polyrepo**: Rejected due to contract drift between UI, API, worker, and schemas.
- **All-Node backend**: Rejected because Python provides stronger ecosystem support for FastAPI, media/transcription, and ML/provider tooling while keeping `apps/web` in TypeScript/Next.js.

## Consequences
- Single repository checkout supports atomic changes across contracts, migrations, API, worker, and UI.
- Requires both Node (`pnpm`) and Python (`uv`/3.12+) toolchains in CI and local dev, or Docker Compose for zero-setup local runs.

