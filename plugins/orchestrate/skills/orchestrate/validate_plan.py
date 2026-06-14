#!/usr/bin/env python3
"""Validate that an implementation plan is orchestrate-ready.

A plan is orchestrate-ready iff EVERY `## Task N: ...` section provides the four
fields the /orchestrate command consumes:
  1. a ledger checkbox          - [ ] / - [x]
  2. **Definition of Done:**    >= 1 bullet
  3. **Verification:**          >= 1 bullet with a `command` and an expected
                                output marker (-> or the unicode arrow)
  4. **Files:**                 the file(s) the task touches

Usage:  python validate_plan.py <plan.md>
Exit 0 if every task is orchestrate-ready; exit 1 (with per-task gaps) otherwise;
exit 2 on usage/IO errors.
"""

import re
import sys
from pathlib import Path

TASK_HEADING = re.compile(r"^##\s+Task\s+([\w.\-]+)", re.MULTILINE)
CHECKBOX = re.compile(r"^\s*-\s*\[[ xX]\]", re.MULTILINE)
DOD = re.compile(r"\*\*Definition of Done:?\*\*(.*?)(?=\n\s*\*\*|\Z)", re.S | re.I)
VERIFICATION = re.compile(r"\*\*Verification:?\*\*(.*?)(?=\n\s*\*\*|\Z)", re.S | re.I)
BULLET = re.compile(r"^\s*-\s+\S", re.MULTILINE)
BACKTICKED = re.compile(r"`[^`]+`")


def split_tasks(text):
    """Return [(label, section_text), ...] for each '## Task ...' heading."""
    matches = list(TASK_HEADING.finditer(text))
    tasks = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        tasks.append((f"Task {m.group(1)}", text[m.start():end]))
    return tasks


def check_task(body):
    gaps = []
    if not CHECKBOX.search(body):
        gaps.append("missing ledger checkbox ('- [ ]')")

    dod = DOD.search(body)
    if not dod or not BULLET.search(dod.group(1)):
        gaps.append("missing or empty **Definition of Done:** (need >= 1 bullet)")

    ver = VERIFICATION.search(body)
    if not ver:
        gaps.append("missing **Verification:** section")
    else:
        has_cmd = BACKTICKED.search(ver.group(1))
        has_expected = ("→" in ver.group(1)) or ("->" in ver.group(1))
        if not has_cmd:
            gaps.append("**Verification:** has no `command` in backticks")
        if not has_expected:
            gaps.append("**Verification:** has no expected output (use '->' or the arrow)")

    if not re.search(r"\*\*Files:?\*\*", body, re.I):
        gaps.append("missing **Files:** line")
    return gaps


def main(argv):
    if len(argv) != 2:
        print("usage: validate_plan.py <plan.md>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"ERROR: plan not found: {path}", file=sys.stderr)
        return 2

    text = path.read_text(encoding="utf-8")
    tasks = split_tasks(text)
    if not tasks:
        print("FAIL: no '## Task N: ...' sections found", file=sys.stderr)
        return 1

    failures = {label: gaps for label, body in tasks if (gaps := check_task(body))}
    if failures:
        print(f"FAIL: {len(failures)} of {len(tasks)} task(s) are not orchestrate-ready:\n")
        for label, gaps in failures.items():
            print(f"  {label}:")
            for gap in gaps:
                print(f"    - {gap}")
        return 1

    print(f"OK: {len(tasks)} task(s) are orchestrate-ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
