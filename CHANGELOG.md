# Changelog

All notable changes to `openspec-sdd-kit` are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning (`vMAJOR.MINOR.PATCH`).

## [Unreleased]

### Added
- **Family preset from inside the project:** `init_project.py --preset-source <folder-in-target-repo>` (e.g. a family-layer submodule) is accepted without `--allow-local-preset`; OpenSpec records it repo-relative (`path: ../<folder>`), so the submodule commit pins the preset. `--preset` accepts preset names from any `--preset-source`.
- **CI submodule checkout:** when the linked preset lives inside a git submodule (per `.gitmodules`), `init_project.py --ci github|gitlab` enables submodule checkout in the installed CI template. The templates note that private submodules need a token.
- **Docs:** README *Families of Projects* (family repo as a submodule at the same path in every project, pointer line in `AGENTS.md`, copied preset); playbook gotcha "presets do not compose" (a change uses exactly one preset; project `rules:`/`context:` are appended).

### Changed
- **Pull request before archive:** the archive is the last commit, after approval. Branches are updated by merging the base branch, never by rebase or squash.
- **After a fix:** every `change.apply.completed` action is repeated; `final-check` also compares the commit recorded in each `done` check.
- **`AGENTS.base.md`:** new section on running the workflow step by step from the CLI, a self-contained repository (tickets are labels, no tracker access needed), and where unrelated defects go.
- **Warnings:** zero warnings beyond the baseline declared in the project's `AGENTS.md`.
- **Tag syntax:** the verification tag comes first in the scenario name (`#### Scenario: [HIL] <name>`).
- **Hardware and manual checks move to `verification.md`:** `[HIL]`/`[manual]` checks are no longer tasks. Each ends as `done` or explicitly `skipped`, so `tasks.md` completes with the code.
- **Review before hardware checks:** `code-review` runs on `change.apply.completed` instead of `change.archive.before` and names the reviewed commit. `sdd-strict` adds `final-check` before archiving (checks closed, code unchanged since the review).
- **Tool/model neutrality:** removed `--claude-shim` / `--also-claude` and every tool-specific path from `init_project.py` and `sync_skills.py`; the portable contract is `AGENTS.md` + `.agents/skills/`. Use `sync_skills.py --target <dir>` for a tool-specific skills folder on a developer machine. `verify_kit.py` fails if onboarding creates unexpected top-level files.
- **Renamed skill** `code-review` -> `sdd-change-review` (avoids clashing with agent tools' built-in commands). The lifecycle action id stays `code-review`.
- **Verification ladder:** `AGENTS.base.md` and presets no longer assume host tests exist. Projects declare the levels they have (build, automated tests, `[HIL]`, `[manual]`); untagged scenarios mean automated tests, all others carry a tag. `run-tests` lists pending `[HIL]`/`[manual]` checks.
- **`sdd-strict`:** saves the fresh review report as `openspec/changes/<change>/review.md` (archived with the change as review evidence); Red-Green pairs apply to host-testable logic, other tasks pair with a tagged verification task.
- **OpenSpec installation** uses OpenSpec's official installer (`OPENSPEC_VERSION` pin, `SHA256SUMS` verification) in docs, the kit's CI and the project CI templates; CI templates note that submodules must be checked out when the preset lives in one.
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
