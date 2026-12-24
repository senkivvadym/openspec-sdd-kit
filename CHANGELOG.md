# Changelog

All notable changes to `openspec-sdd-kit` are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning (`vMAJOR.MINOR.PATCH`).

## [1.1.0] - 2026-12-24

**Pinned OpenSpec CLI:** `v2.4.1` (standalone native binary, zero Node.js)

### Added
- **Non-Software Knowledge-Work Support:**
  - `presets/sdd-non-sw.yaml` with `spec-check`, `rubric-check`, and `non-sw-review` lifecycle hooks enforcing 100% source grounding (`sources/`) and `[DATA GAP]` honesty.
  - `templates/agents/overlays/non-sw.md` (standalone Knowledge-Work constitution) and `templates/agents/overlays/generic-sw.md`.
  - `docs/NON_SWE_GUIDE.md` and automatic `sources/`, `deliverables/`, `evals/` scaffolding in `scripts/init_project.py`.
- **New Shared Skills (`agentskills.io`):**
  - `skills/session-handoff/` (concise `<80`-line `PROGRESS.md` handoffs for Tier L, laptop switching, and autonomous runs).
  - `skills/bootstrap-agents/` (auto-inspects real repo configs to tailor `AGENTS.md` without hallucinating commands).
  - `skills/non-sw-review/` (fresh read-only deliverable, citation, confidentiality, and rubric audit).
- **Reusable Reference Templates (`templates/specs/`):**
  - `legacy-baseline-spec.template.md`, `hardware-interface-spec.template.md`, `eval-rubric.template.md`, `handoff-progress.template.md`, and `adr.template.md` (installable via `--with-templates`).
- **Stealth Corporate Mode:** `--local` flag in `scripts/init_project.py` writing kit paths to `.git/info/exclude` for zero Git diff.
- **Methodology Guide:** `docs/EXECUTION_PATTERNS.md` covering the 5-discipline AI stack, Strangler-Fig brownfield archaeology, execution escalation ladder, human choke points, and model routing.

### Changed
- **Upgraded Presets (`sdd-core`, `sdd-strict`, `config.standalone.yaml`):** Added Clarify interrogation gate (4-8 questions with recommended defaults), Mid-Flight Revision rule, and post-archive Compound Engineering step.
- **Upgraded Skills:** Enriched `code-review` (3-dimension Completeness/Correctness/Coherence + anti-reward-hacking + Non-Goals) and `spec-drift-check` (4-bucket drift taxonomy + severity ordering); all skills now honor `## Workflow Overrides` in `AGENTS.md`.
- **Upgraded `AGENTS.base.md`:** Added `## Workflow Overrides` section and archive truth-hierarchy guardrail.
- **Expanded `scripts/verify_kit.py`:** Covers all 5 skills, `sdd-non-sw` preset, non-SW onboarding, `--with-templates`, and `--local` stealth mode.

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
