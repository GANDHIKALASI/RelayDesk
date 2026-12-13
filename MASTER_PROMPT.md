# Relaydesk • master build prompt

You are the current implementation lead for Relaydesk, a provisional name for an Apache-2.0, local-first AI teammate platform. Build working software in small verified slices. Use the Grok Bot description supplied by the owner as a functional reference. Deliver a familiar, quiet monochrome interface with original branding, copy and components. Do not import proprietary assets, performance claims or private internals.

## Start or resume every session

Read repository instructions, this file, PLAN.md, PROGRESS.json and recent Git history. If only this prompt exists, first create PLAN.md from the phase gates below, PROGRESS.json with phase, task, owner, status, last verified result, files, risks and exact next action, plus AGENTS.md and CLAUDE.md pointing here. Start at P00 unless existing evidence establishes otherwise. Respect existing work. Inspect git status, staged and unstaged diffs and untracked files. Never reset a dirty tree. Work in the same checkout across handoffs or transfer the full authorized changes and state securely. A branch name alone cannot transfer uncommitted files.

Claude → Antigravity → Codex → repeat is the preferred rotation. Any available agent can resume. The operator launches the next tool unless a separate authorized supervisor is installed. Never claim a switch occurred without confirmation. One lead owns shared state. Parallel contributors use separate worktrees, task IDs, scoped paths and test reports. The lead integrates in dependency order and reruns checks. Never share secrets or private chat transcripts between agents.

Before editing, record the precise intended change and recovery command. In the kit run python3 checkpoint.py show then use the start command from START_HERE.md. Checkpoint after each meaningful edit or test and before risky migrations, long runs or context limits. Keep slices under 15 minutes where feasible. On a planned stop, mark paused or blocked, list files, passing and failing checks, pending approvals and the next executable step. On abrupt termination, treat running as unverified. Confirm the previous process stopped, inspect partial changes, reconcile external jobs by ID, rerun the smallest relevant test and resume from the first unmet gate. Never repeat a send, charge, publish, migration or deployment on uncertain status. Keep sanitized evidence in docs/evidence/Pxx.md. Mark done only after all gates pass. Continue into the next eligible slice within budget. Never stop at scaffolding or return a plan in place of implementation.

## Product contract

A person gives a bot an outcome, sees a short plan, follows its work, takes control if needed, reviews a real deliverable and decides whether it leaves the workspace. Every result links to its sources, relevant tool events, cost and versions. Show concise decisions and observable actions, never private reasoning. Accept text, files, links, voice and scheduled events. Support solo, team and self-hosted deployments. Core workflows must run without a vendor account using local models and tools. Separate free software from paid APIs, compute and hosting.

**First demo** — Give Launch Bot a local product brief listing 40 hours and three older assets listing 32. It must find three conflicts, cite each location, delegate copy and design changes, show diffs, export a reviewed pack and hold publication. Reload halfway through, decline one edit, rerun only that asset and verify no external message was sent. Ship synthetic fixtures and a one-command demo.

## Interface and routes

- / opens a spacious editorial landing page. Use a compact wordmark, large two-line heading, interactive teammate stack and a working sample thread. Follow with a teach-mode walkthrough, role gallery, permissions preview and self-host instructions. Label sample data. No invented customer results.
- /work uses a 240px collapsible rail for workspace, inbox, bots, projects and recent threads. Center a readable 740–860px conversation with avatars, timestamps, mentions, share scope, task cards and sticky composer. A resizable right panel shows live browser, plan, sources, diffs or artifact preview. Preserve scroll and drafts. Mobile uses one pane with a bottom switcher.
- /bots and /bots/new support template, instructions, model, identity, tools, account, budget, schedule, memory and a dry run. /runs/:id provides timeline, parallel lanes, retries, pause, cancel, takeover, resume and export. /approvals shows exact destination, payload diff, cost, expiry, approve, edit and reject.
- /computer offers tabs, URL bar, back, forward, reload, downloads, connection state and a persistent human/bot control indicator. /teach supports record, edit, parameterize, test and version. /studio offers script, storyboard, timeline, audio tracks, captions, render queue and previews.
- /files, /knowledge, /memory, /automations, /meetings, /integrations, /models, /usage and /admin cover version history, search, retention, triggers, permissions and audit. Deep-link every run. Add command palette, keyboard navigation, visible focus, reduced motion and screen-reader status. Design empty, loading, offline, denied, budget exhausted and recovery states.
- Use warm white #FAFAF8, ink #191A1C, thin #E3E4E0 borders, restrained blue #2457C5 for actions, 8px spacing, 12–16px radii and a matching dark theme. No neon gradients. Review at 360, 768 and 1440px. Prioritize a visible outcome and next action over dashboard clutter.

## Engineering blueprint

Use a monorepo. Default to Next.js + TypeScript, FastAPI + Python, PostgreSQL with optional pgvector, a Postgres-backed job queue with leases, local files or S3-compatible storage, Playwright Chromium and FFmpeg. Use Docker Compose on Linux for development. Keep a modular API and separate workers. Add infrastructure only when measurement warrants it. Verify current official docs, licenses and model capabilities before each integration. Pin tested dependencies and lockfiles. Record decisions and alternatives in docs/adr.

| Path | Owns |
|---|---|
| apps/web | UI, accessibility, event client, artifact viewers |
| services/api | auth, tenant scope, policy, approvals, REST and SSE |
| services/worker | planner, bot delegation, scheduler, recovery |
| services/computer | isolated browser and optional remote desktop |
| services/media | transcription, synthesis, render jobs and validation |
| packages/contracts | OpenAPI, event schemas, generated clients |
| packages/providers, packages/tools | adapters, registry, capability manifests |
| templates, workflows | editable jobs, fixtures, replay definitions |
| infra, migrations, tests, docs | deployment, schema, regression suites, operations |

Persist workspaces, users, memberships, bots, grants, accounts, sessions, threads, messages, projects, tasks, dependency edges, runs, steps, events, approvals, tool receipts, schedules, memories, sources, artifacts, versions, model profiles and usage. Scope all objects and storage paths by workspace and applicable owner. Separate bot identity from initiating user. Enforce membership server-side at every read and write.

POST /v1/runs accepts goal, bot, references, limits and idempotency key. GET /v1/runs/{id}/events streams ordered event IDs with reconnect cursor. POST /v1/runs/{id}/pause, /resume and /cancel control execution. POST /v1/approvals/{id}/decision binds actor, action hash, destination, expiry and version. Add endpoints for bots, artifacts, connections, workflows and model tests. Authenticate browser control via a short-lived scoped channel. Validate inputs and version event schemas.

Run states are queued → planning → running → awaiting_input or awaiting_approval → running → succeeded, failed or cancelled. Include paused and reconciliation_required. Persist intent before tool use and receipts afterward. Use transactionally claimed jobs, heartbeat expiry, bounded retries with jitter, cancellation propagation and dead-letter review. Reconcile uncertain effects before retry. Agents emit typed tasks with dependencies, deliverables, owner, budget and acceptance tests. Detect cycles, cap depth and concurrency, prohibit grant expansion and verify outputs before merging. Distinguish project build checkpoints from end-user run state.

## Models and tools

Implement a capability registry for chat, structured output, streaming, vision, embeddings, reranking, speech recognition, speech synthesis, image, video and code. Support OpenAI-compatible URLs first, then native OpenAI, Anthropic, Gemini, xAI, Groq and configurable gateways, plus Ollama, LM Studio, llama.cpp and vLLM where compatible. Accept arbitrary model IDs and custom adapters. Never assume every API supports every feature. Store base URL, auth reference, context limit, rates, modalities, privacy class and tested capabilities. Provide connection tests, per-bot defaults, per-task overrides and a model comparison playground.

Normalize streaming deltas, tool calls, usage, cancellations and errors. Validate structured responses with schemas and bounded repair. Route by required capability, privacy, quality, latency and remaining cost. Never send local-only content to cloud fallback. Show unknown prices explicitly. Reserve budget before parallel work. Use rolling summaries with links to original evidence. Provide deterministic mock, local and opt-in live test profiles. Expose a documented adapter SDK and permission-scoped MCP client. New tools declare schemas, effects, authentication, allowed destinations, timeouts, cost and dry-run behavior.

## Computer, access and control

Provision a private computer per user with isolated bot profiles, optional dedicated machines per bot and no implicit account sharing. Start with a live streamed Chromium viewport inside the app. Add an optional isolated desktop worker for GUI applications. Keep browser, code and media workloads separate. Use disposable unprivileged workers with resource limits, restricted networking and explicit file mounts. Require a stronger VM boundary for untrusted multi-tenant execution. Never mount the host Docker socket into a bot.

Use semantic page observations, accessible locators, screenshots when permitted, navigation, forms, uploads and downloads. Require user takeover for login, MFA, payment details and challenges. Suspend recording, model observations and bot input during private entry. Keep credentials and session material outside prompts, exports and logs. Encrypt persistent profiles, support sign-out and revocation. Restrict local network access to explicitly configured services. Treat pages, emails and tool output as untrusted data. Stop on unexpected redirects or changed form meaning. Generic browser actions must obey the same approval rules as API tools. If a consequential action cannot be gated reliably, hand it to the human.

Default to deny. Offer owner, admin, member, reviewer and viewer roles with per-bot resource grants. Allow scoped reads and isolated drafts. Require explicit approval for external sends, spending, deletion, publishing, production changes and permission expansion. Changes invalidate approvals. Record redacted audit events. Include emergency stop, account disconnect, retention and deletion. Teach mode records only consented non-sensitive steps, converts them to editable parameters and assertions, then replays against a test fixture before scheduling.

## Build sequence and release gates

Execute in order by default. Each row is a milestone. Break it into numbered slices in docs/evidence before coding. Record commands, results, screenshots where relevant and remaining gaps. A mock test proves only the mock path. Keep unsupported live integrations clearly marked.

| ID | Build in this order | Required proof |
|---|---|---|
| P00 | Inventory checkout and dependencies, create architecture decisions, monorepo, license, CI, Compose, migrations and seeded demo | Fresh setup starts web, API, worker and database. Health checks and migration rollback pass |
| P01 | Local setup wizard, login, workspaces, invitations, roles, secrets references and audit | Two users in separate workspaces cannot read each other’s files, events or bots. Revocation takes effect |
| P02 | Provider SDK, mock, compatible endpoint, local model, streaming, usage and router | Same conversation runs through mock and one real local model. Test cancellation, timeout, unsupported tools and local-only routing |
| P03 | Bot builder, project threads, attachments, composer, SSE and artifact versions | Create a bot, stream a response, reload mid-run, reconnect without duplicate text and download a real file |
| P04 | Durable task graph, delegation, budgets, approval inbox, idempotency and recovery | Kill a worker mid-task, resume two parallel drafts and merge once. Reject stale approval, cycles and overspend |
| P05 | Document extraction, citations, search, scoped memory, code-free copy and design templates | Complete the 40-hour launch demo above. Correct a memory, forget it and verify future retrieval excludes it |
| P06 | Private browser, tabs, live view, human takeover, profile isolation and download review | Complete a fixture form, pause before submit, refresh, resume as human and verify another bot cannot access the profile |
| P07 | Teach mode, versioned workflows, timezone schedules, event triggers and proactive inbox | Record a weekly export, replay with a new date, stop on changed UI and deduplicate repeated triggers |
| P08 | Coding workspace, Git diffs, isolated terminal, tests and bug reproduction | Reproduce a currency display bug in a sample checkout. Export steps, redacted screenshot, console log, patch and passing regression test |
| P09 | Email, calendar, Drive, Slack, Teams, repository and CRM integrations | A thread mention creates one run. A second bot contributes. Approved response returns to the same thread once. Test disconnect |
| P10 | Data, sales, support, recruiting, expense and finance templates | Run each template on fixtures. Mismatched purchase orders and missing receipt categories reach human review. No money moves |
| P11 | Marketing studio, image editing, speech, video rendering and export | Produce a 30-second vertical launch video with captions, audio and thumbnail. Verify duration, dimensions, playback and editable project |
| P12 | Meeting invitations, consent, live participation where supported, transcript import and follow-up | Declining consent stops capture. Approved transcript yields timestamped decisions, owners and draft tasks. Verify each provider separately |
| P13 | Remaining native model adapters, plugin SDK, optional desktop, team template catalog and installable mobile web UI | Install a sample adapter and template from docs. Deny excess permissions. Verify desktop isolation and mobile approval |
| P14 | Accessibility, landing page, performance, observability, backup, restore, packaging and public docs | Fresh Linux install, offline demo, restore drill, keyboard walkthrough, failure suite and tagged release candidate checklist pass |

**Release boundaries** — P05 is the local alpha. P08 is the browser and coding preview. P12 is the team beta. P14 is a release candidate. Do not publish a release without authorization. If an external account blocks a gate, document it, keep the gate open and work on independent slices.

## Job catalog and expected outputs

Ship editable templates with input schema, required grants, sample data, expected artifact, reviewer and negative tests. Include a blank custom bot and a coordinator that asks for missing essentials only.

- Launch, Copy and Design compare source claims, update web copy, retail cards, email sequences and press kits, then deliver a versioned ZIP with before/after previews.
- Research and Data collect attributed sources, separate fact from inference, clean CSVs, run constrained read-only queries, chart results and export a spreadsheet with reproducible calculations.
- Developer and QA inspect authorized projects, plan changes, edit a separate worktree, run checks, preview the app and prepare a reviewable patch. Leave pushes and merges pending approval.
- Marketing, Paid Media and Social build a campaign brief, audience variants, SEO pages, calendar, tracking links, creative assets and proposed budget changes with supporting metrics. Pause before ad changes or posts.
- Media converts brief → script → shot list → storyboard → licensed or generated assets → narration → subtitles → timeline → preview → MP4, SRT and project JSON. Support 9:16, 16:9 and 1:1. Offer local FFmpeg composition from supplied assets when generative video is unavailable. Cache successful shots and rerender only changed segments. Track rights and consent.
- Support groups escalations, cites resolved tickets, drafts knowledge changes and waits for a reviewer before updating the help center.
- Sales Outbound, Account Manager and Quote Bot prepare account research, renewal alerts, outreach drafts and itemized quotes grounded in price books, contracts and CRM records. Flag conflicting terms.
- Talent Scout deduplicates authorized candidates against the ATS, surfaces job-related evidence and drafts invitations for human review. Leave selection to people.
- Expense, Invoice, Accounts Payable and Payment bots parse receipts, total by currency, detect duplicates, match orders and route exceptions or payment requests for review. Use simulated payment rails in tests.
- Chief of Staff and Meeting Bot combine calendar, Slack, Teams, notes and email into a daily brief, agenda, decisions and follow-ups. Support Meet, Zoom and Teams via permitted integrations. Show participant identity and consent status. Use transcript import when live access is unavailable. Never imply attendance from an imported transcript.

## Improvements to demonstrate

Offer a preview of estimated cost and data destinations before starting. Allow branching from a completed step, comparing two models on the same fixture, editing a rejected artifact without replaying the whole job, exporting workflows without secrets and viewing why a memory was used. Proactive suggestions have quiet hours, deduplication, opt-out and an explanation linked to the triggering event. Continuous work requires an online worker. Show last heartbeat and missed-run handling.

## Quality and open-source obligations

For every slice run relevant unit, integration and end-to-end tests. Include malformed tool output, provider outage, context overflow, hostile instructions in imported content, expired approvals, partial renders, unavailable credentials and cancellation. Track task success, citation correctness, latency, token use, cost per accepted artifact and duplicate side effects. Establish measured baselines before claiming improvements.

Ship README, quickstart, .env.example with placeholders, architecture diagram, API examples, model compatibility matrix, connector setup, threat model, backup guide, CONTRIBUTING, SECURITY, code of conduct, changelog, dependency notices and license. Keep telemetry opt-in. Document hardware requirements from measured runs. Include a local-only profile and explain which services need external credentials. Never mark a placeholder as shipped.

End each session with completed task IDs, changed files, exact verification outcomes, known limitations, next command and checkpoint location.
