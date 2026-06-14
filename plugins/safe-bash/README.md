# safe-bash

A single `PreToolUse(Bash)` hook that auto-approves Bash commands built **only** from
read-only utilities — even when chained with pipes / `&&` / `;` / redirects to
`/dev/null`.

The built-in permission engine matches a command against a *single* prefix rule
(`Bash(grep:*)`), so a composed pipeline like `rg foo | sort | uniq -c` matches nothing
and prompts. This hook parses the whole command and, if every segment is a known
read-only tool with no write/exec escape hatch, returns `permissionDecision: "allow"`.

**Safety stance:** grant-only and fail-open. It never denies; anything it cannot prove
safe falls through to the normal permission flow. Its allowlist never overlaps a
project's deny rules. `sed` and `awk` are intentionally excluded — both can spawn a
shell — so they keep prompting normally.

**Note on reads:** "read-only" means no writes/exec, not no data exposure. The allowlist
includes `cat`/`head`/`tail`, so commands reading sensitive files (`.env`, `~/.ssh/...`)
are auto-approved without a prompt. If that matters for your threat model, add those paths
to your project's deny rules — the deny-list still takes precedence.

Useful on its own in any project; also a companion to the **orchestrate** plugin, whose
headless `acceptEdits` runs deny unlisted commands by default.

## Install

```
/plugin install safe-bash@orchestrate-plugin
```
