#!/usr/bin/env python3
"""PostToolUse hook: validate orchestrate plan files the moment they are written.

Fires after a Write/Edit. If the touched file is a plan under
`docs/superpowers/plans/*.md` (excluding `_`-prefixed helpers), it runs the bundled
`skills/orchestrate/validate_plan.py` (resolved relative to this file's plugin root). On a
validation failure it prints the gaps to stderr and exits 2, so Claude Code feeds them back
to the model to fix BEFORE the plan is presented.

FAIL-OPEN by design: any unexpected condition (bad/empty stdin, non-plan file,
missing validator, subprocess error, validator usage error) exits 0 and stays out
of the way — a bug here must never block ordinary edits.
"""

import json
import subprocess
import sys
from pathlib import Path


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0

    file_path = (data.get("tool_input") or {}).get("file_path") or ""
    if not file_path:
        return 0

    p = Path(file_path)
    parts = set(p.parts)
    is_plan = (
        {"docs", "superpowers", "plans"} <= parts
        and p.suffix == ".md"
        and not p.name.startswith("_")
    )
    if not is_plan:
        return 0

    validator = Path(__file__).resolve().parent.parent / "skills" / "orchestrate" / "validate_plan.py"
    if not validator.is_file() or not p.is_file():
        return 0

    try:
        result = subprocess.run(
            [sys.executable, str(validator), str(p)],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except Exception:
        return 0

    # validate_plan.py: 0 = ok, 1 = parsed but not orchestrate-ready, 2 = usage/IO.
    if result.returncode == 1:
        sys.stderr.write(
            "Plan validation failed (orchestrate plugin: validate_plan.py). "
            "Fix these before presenting the plan to the user:\n\n"
            + (result.stdout or result.stderr or "")
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
