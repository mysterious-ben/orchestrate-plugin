#!/usr/bin/env python3
"""PreToolUse(Bash) hook: auto-approve commands built only from read-only
utilities, even when chained with pipes / && / ; / redirects-to-/dev/null.

The built-in permission engine matches a command against a *single* prefix rule
(e.g. ``Bash(grep:*)``), so a composed pipeline like ``rg foo | sort | uniq -c``
matches nothing and prompts. This hook parses the whole command, and if *every*
segment is a known read-only tool (with no write/exec escape hatch), returns
``permissionDecision: "allow"``.

Safety stance: this hook only ever GRANTS. Anything it cannot prove safe falls
through silently to the normal permission flow (status quo). It never denies, and
its allowlist never overlaps the project's deny rules.
"""

import json
import sys

# Read-only utilities. `find` and `sort` are included but gated below because they
# have write escape hatches. `sed` and `awk` are deliberately EXCLUDED: both can spawn
# a shell (GNU sed's `e` command / `s///e` flag; awk's `system()` / `cmd | getline`),
# so they cannot be proven safe by argument inspection — they fall through to the
# normal permission flow instead.
SAFE_COMMANDS = {
    "grep", "egrep", "fgrep", "rg", "ag",
    "ls", "cat", "head", "tail", "tac", "nl", "rev",
    "wc", "sort", "uniq", "cut", "tr", "fold", "column", "comm", "diff",
    "echo", "printf", "pwd", "basename", "dirname", "realpath", "readlink",
    "stat", "file", "find", "which", "type", "tree",
    "date", "whoami", "hostname", "uname", "id", "locale",
    "jq", "yq", "true", "false", "test",
}

# Commands safe only without these (exact-match) arguments.
GATED_EXACT = {
    "find": {
        "-delete", "-exec", "-execdir", "-ok", "-okdir",
        "-fprint", "-fprint0", "-fprintf", "-fls",
    },
}

DEVNULLISH = {"/dev/null", "/dev/stdout", "/dev/stderr"}


def fall_through() -> None:
    """Emit nothing; let the normal permission flow decide."""
    sys.exit(0)


def is_operator(tok: str) -> bool:
    return bool(tok) and all(c in "();<>|&" for c in tok)


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        fall_through()

    if data.get("tool_name") != "Bash":
        fall_through()

    cmd = (data.get("tool_input") or {}).get("command", "")
    if not cmd.strip():
        fall_through()

    # Constructs we will not reason about safely -> defer to normal flow.
    for bad in ("$(", "`", "<(", ">(", "\n", "\r"):
        if bad in cmd:
            fall_through()

    import shlex

    lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    try:
        tokens = list(lex)
    except ValueError:
        fall_through()  # unbalanced quotes, etc.

    expecting_command = True
    pending_out_redirect = False
    pending_in_redirect = False
    current_cmd = None
    saw_command = False

    for tok in tokens:
        if is_operator(tok):
            if ">" in tok:
                pending_out_redirect, pending_in_redirect = True, False
            elif "<" in tok:
                pending_in_redirect = True
            else:  # | || && ; & ( ) -> new command starts next
                expecting_command, current_cmd = True, None
            continue

        if pending_out_redirect:
            if not (tok.isdigit() or tok in DEVNULLISH or tok.startswith("/dev/fd/")):
                fall_through()  # redirect writes a real file
            pending_out_redirect = False
            continue

        if pending_in_redirect:
            pending_in_redirect = False  # reading an input file is fine
            continue

        if expecting_command:
            name = tok.rsplit("/", 1)[-1]
            if name not in SAFE_COMMANDS:
                fall_through()
            current_cmd, saw_command, expecting_command = name, True, False
            continue

        # tok is an argument to current_cmd -> apply per-command gates.
        # Normalize `--flag=value` to its `--flag` head so `=`-joined forms can't
        # slip past an exact-match gate (e.g. `sort --output=/tmp/x`).
        flag_head = tok.split("=", 1)[0] if tok.startswith("--") else tok
        if current_cmd in GATED_EXACT and flag_head in GATED_EXACT[current_cmd]:
            fall_through()
        if current_cmd == "sort":
            if flag_head == "--output" or (
                tok.startswith("-") and not tok.startswith("--") and "o" in tok
            ):
                fall_through()

    if not saw_command or pending_out_redirect or pending_in_redirect:
        fall_through()

    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            "permissionDecisionReason": (
                "All segments are read-only utilities "
                "(auto-approved by allow_safe_bash hook)."
            ),
        }
    }))
    sys.exit(0)


if __name__ == "__main__":
    main()
