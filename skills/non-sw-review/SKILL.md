---
name: non-sw-review
description: Performs a fresh, read-only deliverable, source-grounding, and rubric audit of an active non-software OpenSpec change (briefs, proposals, policies, research reports, SOPs) against its delta specs, Non-Goals, read-only sources/, evals/ rubric, and AGENTS.md red lines. Use before archiving a Tier M or Tier L non-software OpenSpec change or when an independent factual audit is requested. Do not use to edit deliverables, modify sources/, or review software code diffs (use sdd-change-review for software).
license: MIT
allowed-tools: Read Glob Grep Bash(git diff:*) Bash(git status:*)
metadata:
  author: openspec-sdd-kit
  version: "1.0"
---

# Fresh Read-Only Non-SW Deliverable & Source Audit

## Role & Constraints
- Operate strictly **read-only**. Never modify files in `deliverables/`, `sources/`, `evals/`, or `openspec/`.
- Run from a **fresh context** (no prior drafting conversation) to avoid confirmation bias.
- Verify every cited number and claim directly against files in `sources/` — assume nothing is accurate until confirmed.

## Inputs to Read
1. Workspace `AGENTS.md` (audience, red lines, confidentiality rules, and `## Workflow Overrides`).
2. Active change artifacts under `openspec/changes/<change-name>/`:
   - `proposal.md` (audience, format, Goals, **Non-Goals / Out of Scope**)
   - `specs/**/spec.md` (required sections, length/tone limits, grounding rules, acceptance scenarios)
   - `design.md` (outline and source-to-section map) and `tasks.md`
3. Drafted deliverable(s) under `deliverables/`.
4. Referenced evidence files under `sources/` and grading rubric(s) under `evals/` (if present).

## Audit Checklist (4 Dimensions)
1. **Source Grounding & Honesty:** Every numeric figure, date, and factual claim cites a real file in `sources/` and matches it accurately. Missing evidence is explicitly tagged `[DATA GAP: ...]` with zero fabricated estimates or silent conflict resolution.
2. **Spec Fidelity & Non-Goals:** All required sections, tables, recommendations, and acceptance scenarios are complete; zero Non-Goals violated; no placeholder text remains.
3. **Bounds & Confidentiality:** Word/page/length limits and tone rules are respected; zero exposed PII, credentials, or restricted account numbers; `sources/` untouched (`git status`).
4. **Rubric Alignment (`evals/`):** Score each criterion in the workspace rubric (if present) and verify all Must-Pass binary gates pass.

## Output Format
Start with a one-line verdict:
- **`Verdict: No Critical/High findings.`** or
- **`Verdict: Blocked — N Critical / M High finding(s).`**

Group findings by severity (`Critical`, `High`, `Medium`, `Low`), each with:
- Short title
- Exact deliverable path + section/line reference (and conflicting `sources/` citation if applicable)
- Violated requirement, Non-Goal, or red line
- Minimal recommended fix
