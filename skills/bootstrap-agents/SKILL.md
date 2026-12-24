---
name: bootstrap-agents
description: Inspects a target repository's real build configs, toolchains, CI workflows, or knowledge-work folders right after project onboarding and auto-tailors AGENTS.md with verified commands, targets, and brownfield Do-Not-Touch landmines for human approval. Use once immediately after running init_project.py on a greenfield or brownfield repository. Do not use to backfill specs for untouched legacy modules or modify production source code.
license: MIT
allowed-tools: Read Write Edit Glob Grep Bash(openspec validate:*)
metadata:
  author: openspec-sdd-kit
  version: "1.0"
---

# Bootstrap & Auto-Tailor `AGENTS.md`

## Role & Constraints
- Inspect only real, top-level project files — never guess or invent commands you did not observe. Mark any unknown value `[CONFIRM WITH HUMAN]`.
- **Never boil the ocean:** On brownfield repositories, do NOT generate specs for untouched legacy modules during setup.
- Keep `AGENTS.md` concise (target under ~120 lines) so Tier 0 always-loaded context stays lean.

## Procedure
1. **Inspect the real repository (read-only pass):**
   - Read existing `AGENTS.md` and `openspec/config.yaml`.
   - Check top-level build/config files (only what exists):
     - **C/C++ / Embedded / Qt:** `CMakeLists.txt`, `CMakePresets.json`, `Makefile`, toolchain files, `*.ioc`, linker scripts (`*.ld`), `.clang-format`, `.clang-tidy`, CI workflows (`.github/workflows/`, `.gitlab-ci.yml`).
     - **Rust:** `Cargo.toml`, `rust-toolchain.toml`, `.cargo/config.toml`, CI workflows.
     - **General SW:** `pyproject.toml`, `package.json`, `go.mod`, CI workflows.
     - **Non-SW:** Folder structure (`sources/`, `deliverables/`, `evals/`), existing style guides or templates.
   - In brownfield repos, note obvious generated or vendor-owned directories (`Drivers/`, `CMSIS/`, `vendor/`, `third_party/`, `migrations/`) that agents must not casually modify.
2. **Tailor `AGENTS.md`:**
   - Replace every `<placeholder>` with verified facts found in Step 1: exact build, lint, test, and `openspec validate --all --strict --json` commands; real target MCUs/platforms or audience/output formats.
   - Add a short **Known Landmines / Do-Not-Touch** subsection for brownfield repos if applicable.
   - Put any project-specific review, HIL/flashing, compliance, or publishing checks under `## Workflow Overrides` so kit skills stay fork-free.
3. **Verify & hand off to human:**
   - Run `openspec validate --all --strict --json`.
   - Present a concise summary of what was populated in `AGENTS.md` and list all `[CONFIRM WITH HUMAN]` items for quick sign-off.
