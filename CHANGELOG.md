# Changelog

All notable changes to `openspec-sdd-kit` are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning (`vMAJOR.MINOR.PATCH`).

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
