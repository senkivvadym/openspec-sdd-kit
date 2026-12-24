# Changelog

All notable changes to `openspec-sdd-kit` are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning (`vMAJOR.MINOR.PATCH`).

## [Unreleased]

**Pinned OpenSpec CLI:** `v2.4.1` (standalone native binary, zero Node.js)

### Added
- **Family preset from inside the project:** `init_project.py --preset-source <folder-in-target-repo>` (e.g. a family-layer submodule) is accepted without `--allow-local-preset`; OpenSpec records it repo-relative (`path: ../<folder>`), so the submodule commit pins the preset. `--preset` accepts preset names from any `--preset-source`.
- **CI submodule checkout:** when the linked preset lives inside a git submodule (per `.gitmodules`), `init_project.py --ci github|gitlab` enables submodule checkout in the installed CI template. The templates note that private submodules need a token.
- **Non-Software Knowledge-Work Support (`sdd-non-sw`):**
  - `presets/sdd-non-sw.yaml` with `spec-check`, `rubric-check`, and `non-sw-review` lifecycle hooks enforcing 100% source grounding (`sources/`) and `[DATA GAP]` honesty.
  - `templates/agents/AGENTS.non-sw.md`, `docs/NON_SWE_GUIDE.md`, and automatic `sources/`, `deliverables/`, `evals/` scaffolding when onboarding with `--preset sdd-non-sw`.
- **New Shared Skills (`agentskills.io`):**
  - `skills/session-handoff/` (`<80`-line `PROGRESS.md` handoffs for Tier L and machine switching).
  - `skills/bootstrap-agents/` (inspects real repo configs to auto-tailor `AGENTS.md`).
  - `skills/non-sw-review/` (fresh read-only deliverable, citation, confidentiality, and rubric audit).
- **Stack-Agnostic Reference Templates (`templates/specs/`):** `legacy-baseline-spec.template.md`, `eval-rubric.template.md`, `handoff-progress.template.md`, and `adr.template.md` (installable via `--with-templates`).
- **Stealth Local Mode:** `--local` flag in `scripts/init_project.py` writing kit paths to `.git/info/exclude` for zero Git diff.
- **Docs:** README *Families of Projects*, playbook gotcha *"presets do not compose"*, and `docs/EXECUTION_PATTERNS.md` (5-discipline stack, Strangler-Fig archaeology, execution escalation ladder, human choke points, model routing).

### Changed
- **Pull request before archive:** the archive is the last commit, after approval. Branches are updated by merging the base branch, never by rebase or squash.
- **Hardware and manual checks (`verification.md`) & `final-check`:** `[HIL]`/`[manual]` checks live in `verification.md` next to `tasks.md`; `sdd-strict` saves `review.md` and verifies `verification.md` + reviewed commit in `final-check` before archiving.
- **Upgraded Presets (`sdd-core`, `sdd-strict`, `config.standalone.yaml`):** Added Clarify interrogation gate (4-8 questions with recommended defaults), Mid-Flight Revision rule, and post-archive Compound Engineering step alongside the pilot workflow improvements (warning baseline, tag syntax, repeat checks after fixes).
- **Tool-neutral & stack-agnostic core:** renamed `skills/code-review` to `skills/sdd-change-review` (enriched with 3-dimension/Non-Goals/anti-reward-hacking audit), enriched `skills/spec-drift-check` (4-bucket taxonomy), added `## Workflow Overrides` to `AGENTS.base.md`, and made `AGENTS.base.md` cover the step-by-step CLI route, self-contained repositories, and `## Found Along the Way`.
- **CI matrix:** Removed `macos-latest` from `.github/workflows/validate-kit.yml` (runs on `[ubuntu-latest, windows-latest]`).
- **`.gitattributes`:** `* text=auto eol=lf` for every text file (fixes CRLF-dirty checkouts on Windows/WSL and `-dirty` skill version stamps).

### Removed
- `templates/scripts/install_openspec.py` (superseded by the official installer and `openspec install <version>`).
- **Stack overlays** (`templates/agents/overlays/embedded-cpp|qt-cpp|rust.md`, `--stack`) and **stack review checklists** (`skills/sdd-change-review/references/stack-checklists.md`). Stack/domain rules belong to family layers or projects; the review skill loads a checklist named in the project's `AGENTS.md`, if any.

## [1.0.0] - 2026-12-19

**Pinned OpenSpec CLI:** `v2.4.1` (standalone native binary, zero Node.js)

### Added
- **Playbooks:** Stack-agnostic [`docs/OPENSPEC_PLAYBOOK.md`](docs/OPENSPEC_PLAYBOOK.md) and [`docs/AGENT_SKILLS_GUIDE.md`](docs/AGENT_SKILLS_GUIDE.md) (`agentskills.io`).
- **Presets (`presets/`):** Linkable `sdd-core` and `sdd-strict` OpenSpec `v2.4+` presets with `spec-check`, `run-tests`, and fresh read-only `code-review` lifecycle hooks.
- **Shared Skills (`skills/`):** `agentskills.io`-compliant `code-review` (with progressive-disclosure `references/stack-checklists.md`) and `spec-drift-check`.
- **Templates (`templates/`):** `AGENTS.base.md` + stack overlays (`embedded-cpp`, `qt-cpp`, `rust`), `config.standalone.yaml` & `config.preset.yaml`, and path-filtered GitHub Actions / GitLab CI workflows.
- **Cross-Platform Python 3.9+ Scripts (stdlib-only):**
  - `scripts/init_project.py` (dynamic preset/overlay discovery, local-path safety guard, idempotency, `--claude-shim`, `--also-claude`)
  - `scripts/verify_kit.py` (skills lint, live OpenSpec preset/standalone/archived checks, parity & hygiene checks, E2E + idempotency tests)
  - `templates/scripts/install_openspec.py` (SHA256-verified installer with Windows `WM_SETTINGCHANGE` broadcast & Alpine musl support)
  - `templates/scripts/sync_skills.py` (local or remote `--repo`/`--ref` pinned skill sync with `.kit-version` stamps)
- **Self-CI:** Cross-OS GitHub Actions matrix (`ubuntu-latest`, `windows-latest`, `macos-latest`).
