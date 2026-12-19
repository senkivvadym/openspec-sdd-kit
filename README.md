# openspec-sdd-kit

A practical, **stack- and language-agnostic** Spec-Driven Development (SDD) kit for **[OpenSpec](https://openspec.dev)** (`v2.4.1`, standalone binary — no Node.js) and the **[Agent Skills open standard (`agentskills.io`)](https://agentskills.io)** across singular projects and families of projects (bare-metal/multi-MCU embedded C/C++, Qt desktop apps, Rust, backend services, or mixed-stack teams).

All helper scripts are **stdlib-only Python 3.9+** (zero `pip` dependencies, single cross-platform codebase for Windows, macOS, Linux, and CI).

---

## What This Repository Provides

| Path | Purpose |
|---|---|
| [`scripts/init_project.py`](scripts/init_project.py) | **One-command project onboarding:** initializes `openspec/`, links a preset (or standalone config), generates `AGENTS.md` (+ optional stack overlay), adds CI, optional `CLAUDE.md` shim, syncs skills, and verifies the setup. |
| [`docs/OPENSPEC_PLAYBOOK.md`](docs/OPENSPEC_PLAYBOOK.md) | Complete engineering playbook: Tier S/M/L sizing, repo topologies, greenfield/brownfield/stealth onboarding, day-to-day workflow, Git/CI, drift control, and team consistency. |
| [`docs/AGENT_SKILLS_GUIDE.md`](docs/AGENT_SKILLS_GUIDE.md) | Best-practice guide to `agentskills.io`: `AGENTS.md` vs. Skill vs. OpenSpec vs. MCP boundaries, progressive disclosure, trigger craft, promotion loop, and security hygiene. |
| [`presets/sdd-core.yaml`](presets/sdd-core.yaml) | Linkable OpenSpec `v2.4+` preset: `spec-check` (`auto`) + Red-Green apply + `run-tests` (`auto`) + fresh read-only `code-review` (`suggest`). |
| [`presets/sdd-strict.yaml`](presets/sdd-strict.yaml) | Strict/safety-critical preset: same loop with mandatory (`auto`) `code-review` and explicit resource/timing/failure-mode design rules. |
| [`skills/`](skills/README.md) | Shared, stack-agnostic `agentskills.io` skills (`code-review` with on-demand `references/stack-checklists.md`, and `spec-drift-check`). |
| [`templates/`](templates/agents/AGENTS.base.md) | `AGENTS.base.md` + stack overlays (`embedded-cpp`, `qt-cpp`, `rust`), `openspec/config.yaml` starters, path-filtered GitHub/GitLab CI, and Python installer/sync scripts. |
| [`scripts/verify_kit.py`](scripts/verify_kit.py) | Cross-platform verification suite testing skills (`agentskills.io`), live `openspec preset add`, standalone config, version parity, and end-to-end `init_project.py`. |

---

## 2-Step Quickstart

*(Use `python` on Windows or `python3` on Linux/macOS.)*

### Step 1: Machine Setup (Run Once per Developer / Container)
Install the pinned OpenSpec `v2.4.1` binary (`SHA256SUMS` verified, telemetry disabled) and global OpenSpec runner skills:

```bash
python3 templates/scripts/install_openspec.py
openspec init --tools <your-tool-id> --scope global
```

*(Common `--tools` IDs: `antigravity`, `claude`, `cursor`, `codex`, `github-copilot`, `agents`.)*

### Step 2: Onboard Any Target Project (One Command — Zero Copy-Paste)
Run `init_project.py` pointing at your target repository (add `--dry-run` first to preview):

```bash
# Shared team repo (links remote preset URL + commit SHA; commits skills in-repo for zero-clone onboarding):
python3 scripts/init_project.py \
  --target /path/to/my-device-fw \
  --preset sdd-strict \
  --preset-source https://github.com/<org>/openspec-sdd-kit.git \
  --stack embedded-cpp \
  --ci github \
  --skills project

# Solo or self-contained repo (zero dependency on a second Git repo):
python3 scripts/init_project.py --target /path/to/my-qt-app --preset standalone --stack qt-cpp --skills global
```

**Available options:**
- `--preset`: any preset under `presets/*.yaml` (`sdd-core` *(default)*, `sdd-strict`, or org-added presets) or `standalone`
- `--preset-source`: auto-detects `git remote get-url origin` on this kit repo if set; otherwise pass a Git URL (use `--allow-local-preset` only for local offline testing — never commit machine-local paths)
- `--stack`: `none` *(default)* or any overlay under `templates/agents/overlays/*.md` (`embedded-cpp`, `qt-cpp`, `rust`, or org-added overlays)
- `--ci`: `none` *(default)*, `github`, or `gitlab`
- `--skills`: `global` *(default for solo)*, `project` *(recommended for multi-dev teams — commits `.agents/skills/` so teammates never need to clone this repo)*, or `none`
- **Mixed-team Claude Code support:** add `--claude-shim` (creates 1-line `CLAUDE.md` containing `@AGENTS.md`) and `--also-claude` (mirrors synced skills into `.claude/skills/`)

Then edit the Build/Test commands in `<target>/AGENTS.md` and commit.

---

## Adopting Inside a Private Organization (Mirror / Upstream-Tracked Repo)

GitHub does not allow private forks of public repos, so the cleanest org setup is a **private upstream-tracked repo with additive-only extensions**:

1. **Create private org repo** (e.g. `acme/openspec-sdd-kit`), push a tagged release of this core repo to `main`, and keep `upstream` pointing here.
2. **Extend additively (zero merge conflicts):** Never edit core upstream files (`presets/sdd-core.yaml`, `scripts/*.py`, `skills/code-review/`). Add org assets under your own prefix (`presets/acme-embedded.yaml`, `templates/agents/overlays/acme-stm32.md`, `skills/acme-hil-test/SKILL.md`). Both `init_project.py` and `verify_kit.py` discover them automatically.
3. **Sync upstream releases cleanly:**
   ```bash
   git fetch upstream --tags
   git checkout -b chore/sync-upstream-v1.1.0
   git merge v1.1.0
   python3 scripts/verify_kit.py
   ```
4. **Upgrade downstream projects without extra clones:**
   - Presets: `openspec preset update && openspec validate --all --strict --json`
   - Pinned skills: `python3 sync_skills.py --repo https://github.com/acme/openspec-sdd-kit.git --ref v1.1.0 --target .agents/skills`

---

## Verify This Kit
```bash
python3 scripts/verify_kit.py
```
