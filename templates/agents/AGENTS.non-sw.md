# Knowledge-Work & Deliverables Constitution

> Tier 0 always-loaded context for non-software work (briefs, technical reports, proposals, policies, research, SOPs). Run `bootstrap-agents` to tailor placeholders. Keep under ~120 lines.

## Workspace Overview
- **Initiative:** `<replace with project, engagement, or initiative name>`
- **Primary Audience:** `<e.g., Executive leadership, stakeholders, compliance reviewers>`
- **Output Formats:** `<e.g., Markdown briefs, PDF reports, policy SOPs>`

## Workspace Layout
- `openspec/specs/` — Living standards, style guides, and evergreen reference policies
- `openspec/changes/` — In-flight deliverable briefs (`proposal.md`, delta `specs/`, `design.md`, `tasks.md`, `review.md`, optional `PROGRESS.md`)
- `sources/` — Read-only input evidence (documents, spreadsheets, transcripts, raw notes)
- `deliverables/` — Final generated outputs
- `evals/` — Grading rubrics (`eval-rubric.template.md`) & golden good/bad reference examples

## Workflow Sizing (OpenSpec vs. Direct)
- **Tier S** (typo fix, formatting tweak, minor copy edit with no scope/fact change):
  Edit directly, obey red lines below, and spot-check facts against `sources/`.
- **Tier M** (brief, proposal, policy draft, structured analysis, research report):
  Use OpenSpec (`explore` -> `propose` -> `spec-check` -> `apply` -> `rubric-check` -> fresh read-only `non-sw-review` -> stakeholder/PR approval -> `final-check` -> `archive`).
- **Tier L** (multi-session engagement, RFP response, multi-deliverable report):
  Use OpenSpec and run `session-handoff` to keep a concise `<80`-line `openspec/changes/<name>/PROGRESS.md` (git-ignored or deleted on archive) alongside `tasks.md`.

## Running the OpenSpec Workflow
- **Tier M/L, step by step:** `openspec new change <name>`, then for each artifact (`proposal`, `specs`, `design`, `tasks`) run `openspec instructions <artifact> --change <name>`, write it, and pause for review. Continue with `openspec instructions apply` and `openspec instructions archive` (`--change <name> --json`) and run the actions in their `lifecycle` block.
- **Base branch:** `<branch>`. Update a change branch by merging the base branch into it — never rebase or squash, since `review.md` refers to commits by hash.
- **Review / PR before archive:** get stakeholder approval before archiving; archive as the last commit, then merge with a merge commit.
- **Self-contained:** keep all required facts and evidence inside `sources/` and `openspec/` so any reviewer can verify the deliverable without opening external tools.
- **Unrelated issues found on the way:** do not silently fix out-of-scope documents; record them under `## Found Along the Way` in `design.md`.

## Non-Negotiable Red Lines
- **100% Source Grounding:** Every numeric figure or factual claim must cite a real file in `sources/` (e.g., `[invoice-2026.pdf, p.2]`); never fabricate estimates or citations.
- **Explicit Missing Data:** Mark any missing evidence as `[DATA GAP: <what is missing>]` rather than extrapolating or guessing.
- **Read-Only Evidence:** Never modify files inside `sources/`.
- **Confidentiality:** Never expose raw PII, credentials, or restricted account numbers in `deliverables/`.
- **Scope Discipline:** Stay strictly within the active brief's Goals, Non-Goals, length, and tone limits.
- **Truth Hierarchy:** Never treat `openspec/changes/archive/` as current living policy.

## Workflow Overrides (Optional — Workspace-Specific Additions)
<!-- Add workspace-specific compliance, sign-off, brand-tone, or publishing checks here; kit skills honor this section automatically. -->

## Verification Harness
- **Rubric Audit:** Run `non-sw-review` in a fresh read-only pass against `openspec/changes/<change>/`, `sources/`, and `evals/`.
- **Spec gate:** `openspec validate --all --strict --json`
