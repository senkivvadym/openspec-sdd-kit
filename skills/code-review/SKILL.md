---
name: code-review
description: Performs a fresh, read-only independent code review of an active OpenSpec change's git diff against its delta specs, Non-Goals, design decisions, and the repository's AGENTS.md guardrails. Use before archiving a Tier M or Tier L OpenSpec software change (supersedes openspec-verify-change when configured in change.archive.before) or when an independent defect review is requested. Do not use to edit code, write specs, review non-software deliverables (use non-sw-review), or audit living specs against legacy code (use spec-drift-check).
license: MIT
allowed-tools: Read Glob Grep Bash(git diff:*) Bash(git status:*) Bash(git log:*)
metadata:
  author: openspec-sdd-kit
  version: "1.3"
---

# Fresh Read-Only Code Review

## Role & Constraints
- Operate strictly **read-only**. Do not modify source files, tests, configs, or specs.
- Run from a **fresh context** (no prior implementation conversation) to avoid self-review bias.
- When configured on `change.archive.before`, this skill covers both OpenSpec change verification (completeness/correctness) and `AGENTS.md` / stack defect auditing — do not double-run `openspec-verify-change` alongside it.

## Inputs to Read
1. Repository `AGENTS.md` (engineering guardrails, verification commands, and any `## Workflow Overrides` review checks).
2. Active change artifacts under `openspec/changes/<change-name>/`:
   - `proposal.md` (especially Goals and explicit **Out of Scope / Non-Goals**)
   - `specs/**/spec.md` (all `ADDED`, `MODIFIED`, and `REMOVED` deltas; note `skip_specs: true` in `.openspec.yaml` if present)
   - `design.md` (including resolved decisions and resource/concurrency notes)
   - `tasks.md`
3. Current code and test diff (`git diff` against base branch/commit, plus `git status` for untracked files).
4. Optional stack checklist: if reviewing bare-metal embedded C/C++, Qt C++, or Rust, load [references/stack-checklists.md](references/stack-checklists.md) on demand.

## Review Checklist (3 Dimensions)
1. **Completeness (Spec Conformance & Anti-Reward-Hacking):**
   - Every `ADDED` and `MODIFIED` requirement + `WHEN`/`THEN` scenario has real, non-stubbed behavior and deterministic test coverage (or an explicit `[HIL]` / `[manual]` check for hardware/GUI-only scenarios).
   - Every `REMOVED` behavior and obsolete symbol is cleanly removed.
   - Tests genuinely assert observable contracts without weakening prior assertions, mocking away the unit under test, or bypassing compiler/linter checks.
2. **Correctness (Boundaries, Guardrails & Silent Bugs):**
   - Check empty/zero inputs, max bounds, malformed inputs, partial-state recovery (`reset`/cancel), error counters/codes, and consecutive calls.
   - Verify zero violations of every invariant and `## Workflow Overrides` rule in `AGENTS.md`.
   - Audit narrowing/sign conversions, endianness assumptions, undefined behavior, resource leaks, and concurrency/ISR hazards.
3. **Coherence (Scope & Non-Goals Discipline):**
   - Confirm the diff stays strictly within `proposal.md` Goals and respects every listed **Non-Goal / Out of Scope** item (no unrequested refactors or helpfulness creep).
   - Verify naming, layering, and architecture boundaries match the repository's conventions.

## Output Format
Start with a one-line verdict:
- **`Verdict: No Critical/High findings.`** or
- **`Verdict: Blocked — N Critical / M High finding(s).`**

Group findings by severity (`Critical`, `High`, `Medium`, `Low`), each with:
- Short title
- Exact `file:line` reference
- Violated spec requirement, Non-Goal, or `AGENTS.md` guardrail
- Concrete failure mode and minimal recommended fix
