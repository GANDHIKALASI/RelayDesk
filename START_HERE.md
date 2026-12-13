# Starting Relaydesk

Extract into a new project directory. For an existing repository, merge instructions carefully and preserve existing files. Use Python 3.9+ for the helper. Open the same folder in each coding tool. Keep only one lead active. Paste this into Claude, Antigravity or Codex.

> Read AGENTS.md, MASTER_PROMPT.md, PLAN.md and PROGRESS.json. Act as the implementation lead. Inspect the checkout and verify the last recorded change. Start the first unfinished task, implement it, test it, checkpoint it and continue in phase order. Preserve existing edits. Before stopping record exact next steps and any failures. If a previous session died, reconcile its partial work before retrying. Never fabricate completion.

## Example commands for the lead

Replace sample values with observed facts. Run the first start only on a fresh project.

```bash
python3 checkpoint.py show
python3 checkpoint.py start --agent Claude --task P00.1 --files "none" --test "not run" --risk "inventory pending" --next "git status --short"
python3 checkpoint.py pause --agent Claude --task P00.1 --files "docs/adr/001.md" --test "inventory only" --risk "Compose untested" --next "docker compose config"
python3 checkpoint.py start --agent Antigravity --task P00.1 --files "docs/adr/001.md" --test "pending recheck" --risk "Compose untested" --next "docker compose config"
```

Use save to log intermediate work, pause for handoff, block for a dependency and done only for an entire verified phase. Use the same six flags every time. For done begin --test with “PASS ” followed by evidence. The helper records reports and Git HEAD. It does not execute tests, copy code, lock out concurrent writers or start other tools. Review history for unfinished work when switching phases. Keep PLAN.md synchronized with the phase section of MASTER_PROMPT.md if scope changes.
