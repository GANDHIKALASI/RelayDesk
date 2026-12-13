# RelayDesk

**An Apache-2.0, local-first AI teammate platform.**

Give a bot an outcome, inspect a short plan, follow its work in real time, take control of the browser or workspace when needed, review a real deliverable with citations and diffs, and decide what leaves your workspace.

> **Current Status:** `P01` (Auth, Workspaces, Roles, Invitations, Secrets Refs & Audit) is **complete**. See [PLAN.md](./PLAN.md), [docs/evidence/P00.md](./docs/evidence/P00.md), and [docs/evidence/P01.md](./docs/evidence/P01.md).

---

## Core Principles

- **Local-first & open:** Core workflows run without a vendor account using local models and tools. Free software is kept separate from paid APIs, compute, and hosting.
- **Human-in-the-loop by default:** External sends, spending, deletions, publishing, and permission expansions require explicit human approval with exact payload diffs and expiry.
- **Observable & recoverable:** Every run streams ordered events, persists intent before tool use and receipts afterward, and supports pause, cancel, takeover, and resume.
- **Workspace isolation:** All objects, storage paths, and browser profiles are scoped by workspace and membership.

---

## Architecture

```text
┌───────────────────────────┐      REST / SSE       ┌──────────────────────────┐
│   apps/web (Next.js)      │ ────────────────────▶ │  services/api (FastAPI)  │
│   Monochrome UI & viewers │                       │  Auth, policy, approvals │
└───────────────────────────┘                       └────────────┬─────────────┘
                                                                 │
                                                                 ▼
┌───────────────────────────┐   FOR UPDATE SKIP LOCKED  ┌──────────────────────┐
│ services/worker (Python)  │ ◀────────────────────────▶│     PostgreSQL       │
│ Planner, leases, recovery │                           │ State, runs & queue  │
└───────────────────────────┘                           └──────────────────────┘
```

### Monorepo Layout

| Path | Responsibility |
|---|---|
| `apps/web` | Next.js + TypeScript UI, accessibility, SSE client, artifact viewers |
| `services/api` | FastAPI + Python REST/SSE API, auth, tenant scope, policy, approvals |
| `services/worker` | Postgres-backed durable job runner, planner, delegation, recovery |
| `services/computer` | Isolated browser and optional remote desktop *(upcoming)* |
| `services/media` | Transcription, synthesis, FFmpeg render jobs *(upcoming)* |
| `packages/contracts` | OpenAPI, event schemas, generated clients *(upcoming)* |
| `packages/providers` | Model provider adapters & capability manifests *(upcoming)* |
| `packages/tools` | Tool registry & permission manifests *(upcoming)* |
| `templates` / `workflows` | Editable job templates, synthetic fixtures, replay definitions |
| `migrations` | Reversible SQL migrations (`up`/`down`) and idempotent seed scripts |
| `infra` / `tests` / `docs` | Deployment configs, regression suites, ADRs, and milestone evidence |

---

## Quickstart (Docker Compose)

### Prerequisites
- Docker & Docker Compose
- Git

### 1. Configure environment
```bash
cp .env.example .env
```
The default `.env.example` uses a local-only profile (no external API keys required).

### 2. Start PostgreSQL, API, Worker, and Web
```bash
docker compose up -d --build
```

### 3. Run database migrations and seed the demo workspace
```bash
docker compose exec api python -m migrations.migrate up
docker compose exec api python -m migrations.seed
```

### 4. Verify the running stack
- **Web UI:** [http://localhost:3000](http://localhost:3000) (health: `/api/health`)
- **API Liveness:** [http://localhost:8000/healthz](http://localhost:8000/healthz)
- **API Readiness:** [http://localhost:8000/readyz](http://localhost:8000/readyz)
- **Demo Summary:** [http://localhost:8000/v1/demo/summary](http://localhost:8000/v1/demo/summary)

### Migration Rollback Check
```bash
docker compose exec api python -m migrations.migrate status
docker compose exec api python -m migrations.migrate down --steps 1
docker compose exec api python -m migrations.migrate up
```

---

## Local Development & Tests

### Python (`services/api` & `services/worker`)
```bash
uv venv .venv
source .venv/bin/activate
uv pip install -e "./services/api[dev]" -e "./services/worker[dev]"
pytest services/api/tests services/worker/tests
```

### Web (`apps/web`)
```bash
pnpm install --filter @relaydesk/web
pnpm --filter @relaydesk/web lint
pnpm --filter @relaydesk/web build
```

---

## Roadmap & Release Gates

| Gate | Focus | Status |
|---|---|---|
| **P00** | Monorepo, ADRs, License, CI, Compose, Migrations & Seeded Demo | Done |
| **P01** | Local setup wizard, login, workspaces, invitations, roles, secrets refs & audit | Done |
| **P02** | Provider SDK, mock, compatible endpoint, local model, streaming & router | Next |
| **P03** | Bot builder, project threads, attachments, composer, SSE & artifact versions | Pending |
| **P04** | Durable task graph, delegation, budgets, approval inbox & recovery | Pending |
| **P05** | Document extraction, citations, scoped memory & 40-hour launch demo *(Local Alpha)* | Pending |
| **P06–P14** | Private browser, teach mode, coding workspace, integrations, media studio & RC | Pending |

---

## License

Licensed under the [Apache License, Version 2.0](./LICENSE).
