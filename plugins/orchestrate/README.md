# orchestrate

Autonomously execute an approved implementation plan via `orchestration-worker` →
`completion-auditor` subagents, headless, then hand off for review. Two human
touchpoints: plan approval, and final review + commit.

## Components

- **`skills/orchestrate/SKILL.md`** — the orchestrator instructions (`/orchestrate`,
  user-invocable, never model-auto-started).
- **`skills/orchestrate/orchestrate.sh`** — headless launcher. Self-locates its sibling
  files, validates the plan, strips the SKILL frontmatter, and injects it into
  `claude -p --permission-mode acceptEdits` with `PLAN:` / `VALIDATOR:` / `TEMPLATE:`
  lines.
- **`skills/orchestrate/validate_plan.py`** — canonical plan validator (every `## Task`
  needs a checkbox + Definition of Done + Verification + Files). Used both at wrapper
  preflight and by the write-time hook.
- **`skills/orchestrate/_TEMPLATE.md`** — the orchestrate-ready plan template.
- **`agents/orchestration-worker.md`** — write-capable, implements ONE task to its DoD.
- **`agents/completion-auditor.md`** — read-only PASS/FAIL vs. the DoD.
- **`hooks/validate_plan_hook.py`** (PostToolUse Write|Edit) — validates plan files under
  `docs/superpowers/plans/` the moment they're written; fail-open everywhere else.

## Conventions it expects in the host project

- Plans in `docs/superpowers/plans/`, reports in `docs/superpowers/reports/`.
- A project `.claude/settings.json` with an allow/deny list (the deny-list is the
  destructive floor for headless runs). Install **safe-bash** to auto-approve read-only
  pipelines.
- The final hand-off step invokes the `code-review` skill (read-only) and the permissions
  feedback loop references `fewer-permission-prompts`. Both are expected to be installed; if
  absent, those steps degrade gracefully but are skipped.

See the marketplace root README for install + invocation.
