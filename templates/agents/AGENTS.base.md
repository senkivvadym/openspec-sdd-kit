# Project Engineering Rules

## Workflow Sizing (OpenSpec vs. Direct)
- **Tier S** (typo, comment, build-flag tweak, obvious single-file bugfix with no behavioral contract change):
  Skip OpenSpec. Edit directly, obey guardrails below, and run the Verification Harness.
- **Tier M** (new feature, behavioral contract change, protocol/API/IPC modification, multi-module refactor):
  Use OpenSpec (`explore` -> `propose` -> `spec-check` -> Red-Green `apply` -> fresh read-only review (`sdd-change-review` skill) -> `[HIL]`/`[manual]` checks, if any, done or explicitly skipped (`verification.md`) -> pull request approved -> `archive` -> merge). For multi-file non-behavioral refactors/CI work, set `skip_specs: true` in `.openspec.yaml`.
- **Tier L** (multi-session or architectural work):
  Use OpenSpec and run the `session-handoff` skill to keep a concise `<80`-line `openspec/changes/<name>/PROGRESS.md` (listed in `.gitignore` or deleted before/on archive) alongside `tasks.md`.

## Running the OpenSpec Workflow
- **Tier M/L, step by step:** `openspec new change <name>`, then for each artifact (`proposal`, `specs`, `design`, `tasks`) run `openspec instructions <artifact> --change <name>`, write it, and pause for review. Continue with `openspec instructions apply` and `openspec instructions archive` (`--change <name> --json`) and run the actions in their `lifecycle` block. This works in every tool; the `openspec-propose` skill writes all artifacts at once and skips these reviews.
- Push a change only once its specs exist: strict validation rejects a proposal without specs.
- **Base branch:** `<branch>`. Changes start from it and their pull requests target it. Update a change branch by merging the base branch into it. Never rebase or squash: reviews and checks refer to commits by hash.
- **Pull request before archive:** open it when the code is reviewed and every check is closed. Archive as the last commit, after approval, because an archived change is not edited any more. Then merge with a merge commit.
- **Self-contained:** the repository holds everything the workflow needs. A ticket ID or link is only a label: copy the relevant facts into the change, so it can be understood without opening an external tool. No step may require access to an issue tracker, chat, or hosting platform.
- **Unrelated defects found on the way:** do not fix them in the current change. List them under `## Found Along the Way` in `design.md` and tell the user, who decides whether to record them in the project's issue tracker.

## Boundaries
- **Always:** Obey Domain Guardrails, run the Verification Harness before finishing, and keep changes scoped to the task.
- **Ask First:** Changing public/wire/IPC contracts, adding third-party dependencies, altering memory/timing budgets, or touching safety-critical paths.
- **Never:** Commit secrets, weaken failing test assertions to hide regressions, silently guess ambiguous contracts, or treat `openspec/changes/archive/` as current living truth.

## Core Guardrails
- Keep core business/protocol logic decoupled from platform I/O so it runs cleanly in fast host tests.
- Every bugfix or behavioral change must name its verification before merge: a deterministic automated test, or a tagged `[compile-check]` / `[HIL]` / `[manual]` check from the levels declared below.

## Workflow Overrides (Optional — Project-Specific Additions)
<!-- Add project-specific review, HIL/flash, compliance, or release checks here; kit skills honor this section automatically without forking. -->

## Verification Harness
Declare only the verification levels this project actually has and delete the rest. A spec scenario without a tag is verified by an automated test; tag every other scenario with the level that proves it (`[compile-check]` = proved by a successful build, e.g. static assertions).
- **Build** (zero new warnings; list accepted existing ones here as the baseline): `<exact build command>`
- **Automated tests:** `<exact test command, or "none yet">`
- **`[HIL]` hardware / on-target checks:** `<procedure or rig reference, if any>`
- **`[manual]` manual / system-level checks:** `<procedure reference, if any>`
- **Spec gate:** `openspec validate --all --strict --json`
