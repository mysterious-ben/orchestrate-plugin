# orchestrate-plugin

A personal Claude Code **marketplace** hosting two plugins, extracted from the
`cthulhu-news` project so they can be shared across all your repos:

| Plugin | What it ships | Why it's separate |
|--------|---------------|-------------------|
| **orchestrate** | `/orchestrate` skill + `orchestrate.sh` headless wrapper + `validate_plan.py` + `_TEMPLATE.md`, the `orchestration-worker` & `completion-auditor` agents, and a write-time plan-validation hook | The whole worker→auditor orchestration system |
| **safe-bash** | A `PreToolUse(Bash)` hook that auto-approves read-only pipelines (`grep \| sort \| uniq`, …) | Generic, useful in *every* project; broad always-on effect — kept opt-in, not buried inside orchestrate |

## Install

**From GitHub (after you push this repo):**

```
/plugin marketplace add <you>/orchestrate-plugin
/plugin install orchestrate@orchestrate-plugin
/plugin install safe-bash@orchestrate-plugin
```

**Locally (test before pushing):**

```
/plugin marketplace add /Users/nameless/dev/proj/orchestrate-plugin
/plugin install orchestrate@orchestrate-plugin
/plugin install safe-bash@orchestrate-plugin
```

`safe-bash` is recommended alongside `orchestrate`: headless runs use `acceptEdits`,
where unlisted commands are denied — this hook is what lets workers run read-only
inspection pipelines without prompting.

## Using `orchestrate` after install

- **Interactive:** `/orchestrate <plan>` invokes the skill in your current session.
  (As a plugin skill it may appear namespaced, e.g. `/orchestrate:orchestrate` — check
  `/help` after install.)
- **Headless (primary flow):** the `orchestrate.sh` wrapper now lives in the plugin
  cache, not your repo. It self-locates its siblings, so you only need a stable way to
  call it. Add this to your shell rc:

  ```bash
  orchestrate() {
    local sh
    sh=$(ls -t ~/.claude/plugins/cache/*/orchestrate/*/skills/orchestrate/orchestrate.sh 2>/dev/null | head -1)
    [ -n "$sh" ] || { echo "orchestrate plugin wrapper not found in cache" >&2; return 1; }
    bash "$sh" "$@"
  }
  ```

  Then run `orchestrate <plan>` (or no arg for the newest active plan) from any project
  root. If the glob misses, locate the real path with
  `find ~/.claude/plugins -name orchestrate.sh`.

## Per-project assumptions

The orchestrate plugin keeps these **project-relative** by design (they're artifacts of
the repo you orchestrate, not the tool):

- Plans live in `docs/superpowers/plans/`, reports in `docs/superpowers/reports/`
  (the superpowers convention).
- Permissions come from each project's `.claude/settings.json` allow/deny list —
  intentionally **not** shipped in the plugin, since the safe commands differ per stack
  (a Python repo's `uv`/`ruff`/`pytest` ≠ a JS repo's). The `safe-bash` hook covers the
  generic read-only commands everywhere.

## Layout

```
.claude-plugin/marketplace.json     # lists both plugins
plugins/orchestrate/
  .claude-plugin/plugin.json
  skills/orchestrate/{SKILL.md, orchestrate.sh, validate_plan.py, _TEMPLATE.md}
  agents/{orchestration-worker.md, completion-auditor.md}
  hooks/{hooks.json, validate_plan_hook.py}
plugins/safe-bash/
  .claude-plugin/plugin.json
  hooks/{hooks.json, allow_safe_bash.py}
```
