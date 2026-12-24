# Project Engineering Rules

## Workflow Sizing (OpenSpec vs. Direct)
- **Tier S** (typo, comment, build-flag tweak, obvious single-file bugfix with no behavioral contract change):
  Skip OpenSpec. Edit directly, obey guardrails below, and run the Verification Harness.
- **Tier M** (new feature, behavioral contract change, protocol/API/IPC modification, multi-module refactor):
  Use OpenSpec (`explore` -> `propose` -> `spec-check` -> Red-Green `apply` -> fresh read-only `code-review` -> `archive`). For multi-file non-behavioral refactors/CI work, set `skip_specs: true` in `.openspec.yaml`.
- **Tier L** (multi-session or architectural work):
  Use OpenSpec and run the `session-handoff` skill to maintain a concise `<80`-line `openspec/changes/<name>/PROGRESS.md` across fresh sessions (deleted before/on archive).

## Boundaries
- **Always:** Obey Domain Guardrails, run the Verification Harness before finishing, and keep changes scoped to the task.
- **Ask First:** Changing public/wire/IPC contracts, adding third-party dependencies, altering memory/timing budgets, or touching safety-critical paths.
- **Never:** Commit secrets, weaken failing test assertions to hide regressions, silently guess ambiguous contracts, or treat `openspec/changes/archive/` as current living truth.

## Core Guardrails
- Keep core business/protocol logic decoupled from platform I/O so it runs cleanly in fast host tests.
- Every bugfix or behavioral change must have deterministic test coverage (or an explicit `[HIL]` / `[manual]` check for hardware/GUI-only paths) before merge.

## Workflow Overrides (Optional — Project-Specific Additions)
<!-- Add project-specific review, HIL/flash, compliance, or release checks here; kit skills honor this section automatically without forking. -->

## Verification Harness
- Build: `<replace with exact build command enforcing warnings-as-errors>`
- Test: `<replace with exact automated test command>`
- Spec gate: `openspec validate --all --strict --json`
