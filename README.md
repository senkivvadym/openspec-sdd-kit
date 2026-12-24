# openspec-sdd-kit

A practical, **stack- and domain-agnostic** Spec-Driven Development (SDD) kit for **[OpenSpec](https://openspec.dev)** (`v2.4.1`, standalone binary — no Node.js) and the **[Agent Skills open standard (`agentskills.io`)](https://agentskills.io)** across both **software engineering** (bare-metal/multi-MCU embedded C/C++, Qt desktop apps, Rust, backend/general software) and **non-software knowledge work** (briefs, proposals, research reports, policies, SOPs).

All helper scripts are **stdlib-only Python 3.9+** (zero `pip` dependencies, single cross-platform codebase for Windows, macOS, Linux, and CI).

---

## What This Repository Provides

| Path | Purpose |
|---|---|
| [`scripts/init_project.py`](scripts/init_project.py) | **One-command project onboarding:** initializes `openspec/`, links a preset (or standalone config), generates `AGENTS.md` (+ stack/non-SW overlay), supports `--local` stealth mode (`.git/info/exclude`), `--with-templates`, CI, `--claude-shim`, skill sync, and live verification. |
| [`docs/OPENSPEC_PLAYBOOK.md`](docs/OPENSPEC_PLAYBOOK.md) | Complete engineering playbook: Tier S/M/L sizing, repo topologies, greenfield/brownfield/stealth onboarding, day-to-day workflow, Git/CI, drift control, and team consistency. |
| [`docs/NON_SWE_GUIDE.md`](docs/NON_SWE_GUIDE.md) | Knowledge-work SDD guide: `sdd-non-sw` preset, read-only `sources/`, `deliverables/`, `evals/`, 100% source grounding, and `[DATA GAP]` rules. |
| [`docs/EXECUTION_PATTERNS.md`](docs/EXECUTION_PATTERNS.md) | 5-discipline AI stack, brownfield Strangler-Fig archaeology, 6 execution patterns, 3 human gates, model routing, and `PROGRESS.md` handoffs. |
| [`docs/AGENT_SKILLS_GUIDE.md`](docs/AGENT_SKILLS_GUIDE.md) | Best-practice guide to `agentskills.io`: `AGENTS.md` vs. Skill vs. OpenSpec vs. MCP boundaries, progressive disclosure, trigger craft, promotion loop, and security hygiene. |
| [`presets/`](presets/) | Linkable OpenSpec `v2.4+` presets: `sdd-core.yaml`, `sdd-strict.yaml` (safety/embedded), and `sdd-non-sw.yaml` (knowledge work & deliverables). |
| [`skills/`](skills/README.md) | 5 shared `agentskills.io` skills: `code-review`, `non-sw-review`, `spec-drift-check`, `session-handoff`, and `bootstrap-agents`. |
| [`templates/`](templates/) | `AGENTS.base.md` (with `## Workflow Overrides`) + overlays (`embedded-cpp`, `qt-cpp`, `rust`, `generic-sw`, `non-sw`), reference spec templates (`legacy-baseline-spec`, `hardware-interface-spec`, `eval-rubric`, `handoff-progress`, `adr`), OpenSpec configs, CI, and Python scripts. |
| [`scripts/verify_kit.py`](scripts/verify_kit.py) | Cross-platform verification suite testing all skills (`agentskills.io`), live `openspec preset add`, standalone parity, version parity, and end-to-end `init_project.py` (SWE, non-SW, stealth `--local`, idempotency, `--force`). |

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
# Embedded/strict team repo (links remote preset URL + commit SHA; commits skills in-repo):
python3 scripts/init_project.py \
  --target /path/to/my-device-fw \
  --preset sdd-strict \
  --preset-source https://github.com/<org>/openspec-sdd-kit.git \
  --stack embedded-cpp \
  --ci github \
  --skills project

# Non-software knowledge-work repo (auto-selects sdd-non-sw + scaffolds sources/, deliverables/, evals/):
python3 scripts/init_project.py \
  --target /path/to/q1-client-brief \
  --stack non-sw \
  --preset-source https://github.com/<org>/openspec-sdd-kit.git \
  --skills global

# Stealth mode in a shared client/corporate repo (writes .git/info/exclude; zero Git diff):
python3 scripts/init_project.py --target /path/to/client-repo --preset standalone --stack generic-sw --local

# Solo self-contained repo:
python3 scripts/init_project.py --target /path/to/my-qt-app --preset standalone --stack qt-cpp --skills global
```

**Available options:**
- `--preset`: any preset under `presets/*.yaml` (`sdd-core`, `sdd-strict`, `sdd-non-sw`, or org-added presets) or `standalone`
- `--preset-source`: auto-detects `git remote get-url origin` on this kit repo if set; otherwise pass a Git URL (use `--allow-local-preset` only for local offline testing — never commit machine-local paths)
- `--stack`: `none` *(default)* or any overlay under `templates/agents/overlays/*.md` (`embedded-cpp`, `qt-cpp`, `rust`, `generic-sw`, `non-sw`, or org-added overlays)
- `--local`: stealth mode for shared/client repos (appends kit paths to `.git/info/exclude`, skips CI files)
- `--with-templates`: copies `templates/specs/*.md` into `<target>/openspec/templates/`
- `--ci`: `none` *(default)*, `github`, or `gitlab`
- `--skills`: `global` *(default for solo)*, `project` *(recommended for multi-dev teams)*, or `none`
- **Mixed-team Claude Code support:** add `--claude-shim` (creates 1-line `CLAUDE.md` containing `@AGENTS.md`) and `--also-claude` (mirrors synced skills into `.claude/skills/`)

Then ask your AI agent to run the **`bootstrap-agents`** skill to auto-fill verified Build/Test commands and legacy landmines in `<target>/AGENTS.md`.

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
