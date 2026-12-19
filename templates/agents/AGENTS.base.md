# Project Engineering Rules

## Workflow Sizing (OpenSpec vs. Direct)
- **Tier S** (typo, comment, build-flag tweak, obvious single-file bugfix with no behavioral contract change):
  Skip OpenSpec. Edit directly, obey guardrails below, and run the Verification Harness.
- **Tier M** (new feature, behavioral contract change, protocol/API/IPC modification, multi-module refactor):
  Use OpenSpec (`explore` -> `propose` -> `spec-check` -> Red-Green `apply` -> fresh read-only `code-review` -> `archive`). For multi-file non-behavioral refactors/CI work, set `skip_specs: true` in `.openspec.yaml`.
- **Tier L** (multi-session or architectural work):
  Use OpenSpec and record fresh-session handoff notes directly in `openspec/changes/<name>/tasks.md` (or an ephemeral, git-excluded `PROGRESS.md`).

## Boundaries
- **Always:** Obey Domain Guardrails, run the Verification Harness before finishing, and keep changes scoped to the task.
- **Ask First:** Changing public/wire/IPC contracts, adding third-party dependencies, altering memory/timing budgets, or touching safety-critical paths.
- **Never:** Commit secrets, weaken failing test assertions to hide regressions, or silently guess ambiguous contracts.

## Core Guardrails
- Keep core business/protocol logic decoupled from platform I/O so it runs cleanly in fast host tests.
- Every bugfix or behavioral change must have deterministic test coverage (or an explicit `[HIL]` / `[manual]` check for hardware/GUI-only paths) before merge.

## Verification Harness
- Build: `<replace with exact build command enforcing warnings-as-errors>`
- Test: `<replace with exact automated test command>`
- Spec gate: `openspec validate --all --strict --json`
