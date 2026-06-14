# <Feature> Implementation Plan

> **Orchestrate-ready plan.** Fill this in and keep each task's four fields
> (checkbox · Definition of Done · Verification · Files). Then run
> `/orchestrate <path-to-this-plan>.md`. The command validates the plan with the plugin's
> `skills/orchestrate/validate_plan.py` at preflight and refuses to run if any task is missing
> a field. Tasks run in dependency order; independent tasks (disjoint **Files**) may run in
> parallel. Do NOT add per-task `git commit` steps — the user commits once at the end.

> **Planning rigor (apply while writing the plan):**
> - **Grep-confirm removals.** Any "remove X" / "X is now unused" claim must be verified by
>   a grep during planning (cite the search) before it goes in the plan.
> - **Anchored verification.** Prefer exact / full-line greps and explicit expected output
>   over loose substring counts — avoid `grep -c` that can miscount.

**Goal:** <one sentence describing what this builds>

---

## Task 1: <imperative title, e.g. Add the RSS feed endpoint>

- [ ] **Task 1** — implemented and verified

**Files:** path/to/file.py (modify), tests/test_x.py (create)
**Depends on:** none

**Definition of Done:**
- <objective, checkable criterion — what must be true when done>
- <another objective criterion>

**Verification:**
- `uv run pytest tests/test_x.py -q` -> all tests pass
- `uv run python -c "import x; print(hasattr(x, 'foo'))"` -> True

---

## Task 2: <imperative title>

- [ ] **Task 2** — implemented and verified

**Files:** path/to/other.py (modify)
**Depends on:** Task 1

**Definition of Done:**
- <objective, checkable criterion>

**Verification:**
- `ruff check path/to/other.py` -> no errors
