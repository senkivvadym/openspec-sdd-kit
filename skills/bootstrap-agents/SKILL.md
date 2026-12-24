---
name: bootstrap-agents
description: Inspects a target repository's real build manifests, CI workflows, or knowledge-work folders right after project onboarding and auto-tailors AGENTS.md with verified verification levels, base branch, and brownfield Do-Not-Touch landmines for human approval. Use once immediately after running init_project.py on a greenfield or brownfield repository. Do not use to backfill specs for untouched legacy modules or modify production source code.
license: MIT
allowed-tools: Read Write Edit Glob Grep Bash(openspec validate:*)
metadata:
  author: openspec-sdd-kit
  version: "1.1"
---

# Bootstrap & Auto-Tailor `AGENTS.md`

## Role & Constraints
- Inspect only real, top-level project files — never guess or invent commands you did not observe. Mark any unknown value `[CONFIRM WITH HUMAN]`.
- **Never boil the ocean:** On brownfield repositories, do NOT generate specs for untouched legacy modules during setup.
- Keep `AGENTS.md` concise (target under ~120 lines) so Tier 0 always-loaded context stays lean.

## Procedure
1. **Inspect the real repository (read-only pass):**
   - Read existing `AGENTS.md`, `openspec/config.yaml`, and any linked family layer constitution referenced by the project.
   - Inspect top-level build/project manifests, task runners, linter configs, CI workflows, and Git default branch — or for non-SW workspaces, inspect `sources/`, `deliverables/`, `evals/`, and existing style guides.
   - In brownfield repositories, note obvious vendor-owned, generated, or fragile legacy directories that agents must not casually modify.
2. **Tailor `AGENTS.md`:**
   - Replace every `<placeholder>` with verified facts found in Step 1:
     - **Base branch** (e.g., `main`, `develop`).
     - **Verification Harness levels** actually present in this repository (delete unused levels): exact **Build** command (plus accepted warning baseline if any), **Automated tests** command (or `"none yet"`), and any **`[HIL]`** or **`[manual]`** procedure references — or for non-SW workspaces, audience, output formats, and rubric checks.
   - Add a short **Known Landmines / Do-Not-Touch** subsection for brownfield repos if applicable.
   - Put any project-specific review checklists, hardware/release, or compliance checks under `## Workflow Overrides` so kit skills stay fork-free.
3. **Verify & hand off to human:**
   - Run `openspec validate --all --strict --json`.
   - Present a concise summary of what was populated in `AGENTS.md` and list all `[CONFIRM WITH HUMAN]` items for quick sign-off.
