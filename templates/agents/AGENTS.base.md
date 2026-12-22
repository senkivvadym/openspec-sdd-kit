# Project Engineering Rules

## Workflow Sizing (OpenSpec vs. Direct)
- **Tier S** (typo, comment, build-flag tweak, obvious single-file bugfix with no behavioral contract change):
  Skip OpenSpec. Edit directly, obey guardrails below, and run the Verification Harness.
- **Tier M** (new feature, behavioral contract change, protocol/API/IPC modification, multi-module refactor):
  Use OpenSpec (`explore` -> `propose` -> `spec-check` -> Red-Green `apply` -> fresh read-only review (`sdd-change-review` skill) -> `[HIL]`/`[manual]` checks, if any, done or explicitly skipped (`verification.md`) -> `archive`). For multi-file non-behavioral refactors/CI work, set `skip_specs: true` in `.openspec.yaml`.
- **Tier L** (multi-session or architectural work):
  Use OpenSpec and record fresh-session handoff notes directly in `openspec/changes/<name>/tasks.md` (or an ephemeral, git-excluded `PROGRESS.md`).

## Boundaries
- **Always:** Obey Domain Guardrails, run the Verification Harness before finishing, and keep changes scoped to the task.
- **Ask First:** Changing public/wire/IPC contracts, adding third-party dependencies, altering memory/timing budgets, or touching safety-critical paths.
- **Never:** Commit secrets, weaken failing test assertions to hide regressions, or silently guess ambiguous contracts.

## Core Guardrails
- Keep core business/protocol logic decoupled from platform I/O so it runs cleanly in fast host tests.
- Every bugfix or behavioral change must name its verification before merge: a deterministic automated test, or a tagged `[compile-check]` / `[HIL]` / `[manual]` check from the levels declared below.

## Verification Harness
Declare only the verification levels this project actually has and delete the rest. A spec scenario without a tag is verified by an automated test; tag every other scenario with the level that proves it (`[compile-check]` = proved by a successful build, e.g. static assertions).
- **Build** (warnings as errors): `<exact build command>`
- **Automated tests:** `<exact test command, or "none yet">`
- **`[HIL]` hardware / on-target checks:** `<procedure or rig reference, if any>`
- **`[manual]` manual / system-level checks:** `<procedure reference, if any>`
- **Spec gate:** `openspec validate --all --strict --json`
