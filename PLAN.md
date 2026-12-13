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
