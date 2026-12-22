# openspec-sdd-kit Engineering Rules

## Purpose
This repository (**`openspec-sdd-kit`**) is a stack-agnostic Spec-Driven Development kit: engineering playbooks (`docs/`), OpenSpec `v2.4.x` preset collection (`presets/`), shared `agentskills.io` compound skills (`skills/`), stdlib-only Python 3 onboarding & sync scripts (`scripts/`, `templates/scripts/`), and copy-pasteable project templates (`templates/`).

## Guardrails
- **Keep core assets stack-agnostic:** Never hardcode language- or build-system-specific commands in `presets/*.yaml`, `docs/OPENSPEC_PLAYBOOK.md`, `docs/AGENT_SKILLS_GUIDE.md`, or `templates/agents/AGENTS.base.md`. Stack- and domain-specific rules (languages, toolchains, coding standards) do not ship with this kit: family layers or projects add them to their own `AGENTS.md`. Keep predefined content minimal so projects are never forced into it.
- **YAML safety for OpenSpec `v2.4.x`:** In `presets/*.yaml` and `templates/openspec/*.yaml`, always double-quote list strings containing `: ` (colon + space) so YAML does not parse them as mappings.
- **Strict `agentskills.io` compliance:** Every skill under `skills/<name>/SKILL.md` must have valid YAML frontmatter where `name` matches the folder name (`^[a-z0-9]+(-[a-z0-9]+)*$`, <= 64 chars), third-person `description` (<= 1024 chars) includes positive and negative triggers, `allowed-tools` covers every command referenced in the body, body stays under 500 lines, and all relative links resolve.
- **No external tool lock-in:** Never require or name a particular issue tracker, chat, or AI tool in presets, skills, or `AGENTS.base.md`. Ticket IDs are labels only. CI templates for specific platforms stay optional.
- **Zero external Python dependencies:** All scripts under `scripts/` and `templates/scripts/` must use Python 3.9+ stdlib only (no `pip install`), run identically on Windows/macOS/Linux, and stay LF-only (`.gitattributes`).
- **Zero duplication:** Presets govern SDD workflow artifacts and lifecycle checkpoints; `AGENTS.md` governs always-on engineering laws and verification harnesses; `skills/` governs on-demand procedures. Keep `templates/openspec/config.standalone.yaml` aligned with `presets/sdd-core.yaml`.
- **Pin tool versions explicitly:** Keep the pinned OpenSpec CLI version (`v2.4.1`) synchronized across `README.md`, `AGENTS.md`, `docs/`, `templates/scripts/`, `templates/ci/`, and `.github/workflows/` (enforced mechanically by `scripts/verify_kit.py`).

## Verification Harness
Run the full verification script before committing changes (Windows / macOS / Linux / CI):
- `python3 scripts/verify_kit.py` (or `python scripts/verify_kit.py` on Windows)

This validates every `skills/*/SKILL.md` (`agentskills.io`), tests every `presets/*.yaml` and `config.standalone.yaml` against live OpenSpec (`preset add` + `validate --strict` + `validate --archived` + `lifecycle actions` + `new change` + `instructions apply`), checks `v2.4.1` version parity and Python syntax/LF hygiene, and tests `scripts/init_project.py` (safety guard, end-to-end onboarding, and no-`--force` idempotency).
