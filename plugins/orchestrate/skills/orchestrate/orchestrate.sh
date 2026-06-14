#!/usr/bin/env bash
# Headless launcher for the orchestrate skill (shipped as a Claude Code plugin).
# Runs the orchestrator in a fresh, low-context `claude -p` process with acceptEdits
# (worker file edits auto-accepted; Bash still governed by the *project's*
# .claude/settings.json allow/deny + the safe-bash hook). Never skips permissions —
# the deny-list is the safety net.
#
# Headless does NOT expand `/orchestrate` (user-invoked skills/commands don't expand
# under `claude -p`), so we INJECT the SKILL.md body (frontmatter stripped) as the -p
# prompt and append PLAN:/VALIDATOR:/TEMPLATE: lines. The script self-locates its
# sibling files, so it works wherever the plugin is installed; the plan/reports stay
# relative to the project you run it in. Stays non-`--bare` so skills/agents/hooks/
# settings/CLAUDE.md are all discovered.
set -euo pipefail

# Self-locate: SKILL.md, validate_plan.py and _TEMPLATE.md ship next to this script.
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
skill="$here/SKILL.md"
validator="$here/validate_plan.py"
template="$here/_TEMPLATE.md"

# Operate on the project you invoked this from.
root="$(git rev-parse --show-toplevel)"
cd "$root"

plan="${1:-}"
if [[ -z "$plan" ]]; then
  plan="docs/superpowers/plans/$(ls -t docs/superpowers/plans | grep '\.md$' | grep -v '^_' | head -1)"
fi
if [[ ! -f "$plan" ]]; then
  echo "No plan found (arg or newest active in docs/superpowers/plans/): '$plan'" >&2
  exit 1
fi
if [[ ! -f "$skill" ]]; then
  echo "Skill instructions not found next to wrapper: '$skill'" >&2
  exit 1
fi

# Preflight: refuse to spawn anything for a plan that is not orchestrate-ready.
if ! python3 "$validator" "$plan"; then
  echo "Plan failed validation (see above). Fix it before orchestrating: '$plan'" >&2
  exit 1
fi

# Strip the YAML frontmatter (up to and including the 2nd `---` line), leaving the
# orchestrator instructions. Inject them as the -p prompt with the plan + the absolute
# paths to the validator/template the orchestrator needs (it runs in $root, not here).
body="$(awk 'f>=2{print} /^---[[:space:]]*$/{f++}' "$skill")"
prompt="$body

PLAN: $plan
VALIDATOR: $validator
TEMPLATE: $template"

mkdir -p docs/superpowers/reports
# The .log captures ALL orchestrator stdout (debugging). The structured report is the .md the
# orchestrator writes under docs/superpowers/reports/.
log="docs/superpowers/reports/$(basename "${plan%.md}")-$(date +%F).log"

echo "Orchestrating (headless): $plan" >&2
echo "Log: $log" >&2
# Fallback if the injected body proves too long / better as system context:
#   claude -p --permission-mode acceptEdits --append-system-prompt-file "$skill" "PLAN: $plan ..."
claude -p --permission-mode acceptEdits "$prompt" 2>&1 | tee "$log"
