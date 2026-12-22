# openspec-sdd-kit

A practical, **stack- and language-agnostic** Spec-Driven Development (SDD) kit for **[OpenSpec](https://openspec.dev)** (`v2.4.1`, standalone binary — no Node.js) and the **[Agent Skills open standard (`agentskills.io`)](https://agentskills.io)** across singular projects and families of projects (bare-metal/multi-MCU embedded C/C++, Qt desktop apps, Rust, backend services, or mixed-stack teams).

All helper scripts are **stdlib-only Python 3.9+** (zero `pip` dependencies, single cross-platform codebase for Windows, macOS, Linux, and CI).

---

## What This Repository Provides

| Path | Purpose |
|---|---|
| [`scripts/init_project.py`](scripts/init_project.py) | **One-command project onboarding:** initializes `openspec/`, links a preset (or standalone config), generates a stack-agnostic `AGENTS.md`, adds CI, syncs skills, and verifies the setup. |
| [`docs/OPENSPEC_PLAYBOOK.md`](docs/OPENSPEC_PLAYBOOK.md) | Complete engineering playbook: Tier S/M/L sizing, repo topologies, greenfield/brownfield/stealth onboarding, day-to-day workflow, Git/CI, drift control, and team consistency. |
| [`docs/AGENT_SKILLS_GUIDE.md`](docs/AGENT_SKILLS_GUIDE.md) | Best-practice guide to `agentskills.io`: `AGENTS.md` vs. Skill vs. OpenSpec vs. MCP boundaries, progressive disclosure, trigger craft, promotion loop, and security hygiene. |
| [`presets/sdd-core.yaml`](presets/sdd-core.yaml) | Linkable OpenSpec `v2.4+` preset: `spec-check` (`auto`) + Red-Green apply + `run-tests` (`auto`) + fresh read-only `code-review` (`suggest`). |
| [`presets/sdd-strict.yaml`](presets/sdd-strict.yaml) | Strict/safety-critical preset: same loop with mandatory (`auto`) `code-review`, a `final-check` before archiving, and explicit resource/timing/failure-mode design rules. |
| [`skills/`](skills/README.md) | Shared, stack-agnostic `agentskills.io` skills (`sdd-change-review` and `spec-drift-check`). |
| [`templates/`](templates/agents/AGENTS.base.md) | Stack-agnostic `AGENTS.base.md`, `openspec/config.yaml` starters, path-filtered GitHub/GitLab CI, and the skills sync script. |
| [`scripts/verify_kit.py`](scripts/verify_kit.py) | Cross-platform verification suite testing skills (`agentskills.io`), live `openspec preset add`, standalone config, version parity, and end-to-end `init_project.py`. |

---

## 2-Step Quickstart

*(Use `python` on Windows or `python3` on Linux/macOS.)*

### Step 1: Machine Setup (Run Once per Developer / Container)
Install the pinned OpenSpec `v2.4.1` binary with OpenSpec's official installer (it verifies the release's `SHA256SUMS`), disable telemetry, and install OpenSpec's runner skills globally:

```bash
# Linux / macOS (official installer: pinned version, SHA256SUMS verified)
curl -fsSL https://openspec.dev/cli/install.sh | OPENSPEC_VERSION=v2.4.1 sh
# Windows (PowerShell)
$env:OPENSPEC_VERSION = "v2.4.1"; irm https://openspec.dev/cli/install.ps1 | iex

openspec config set telemetry.enabled false   # or export OPENSPEC_TELEMETRY=0
openspec init --tools <your-tool-id> --scope global
```

Later upgrades: `openspec install <version>`.

*(Run `openspec init --help` for the list of supported `--tools` IDs.)*

### Step 2: Onboard Any Target Project (One Command — Zero Copy-Paste)
Run `init_project.py` pointing at your target repository (add `--dry-run` first to preview):

```bash
# Shared team repo (links remote preset URL + commit SHA; commits skills in-repo for zero-clone onboarding):
python3 scripts/init_project.py \
  --target /path/to/my-device-fw \
  --preset sdd-strict \
  --preset-source https://github.com/<org>/openspec-sdd-kit.git \
  --ci github \
  --skills project

# Solo or self-contained repo (zero dependency on a second Git repo):
python3 scripts/init_project.py --target /path/to/my-app --preset standalone --skills global
```

**Available options:**
- `--preset`: `sdd-core` *(default)*, `sdd-strict`, `standalone`, or any preset name available at `--preset-source` (e.g. a family preset)
- `--preset-source`: a Git URL, or a folder **inside the target repo** (e.g. a family-layer submodule; stored repo-relative). Auto-detects `git remote get-url origin` on this kit if omitted (use `--allow-local-preset` only for local offline testing — never commit machine-local paths)
- `--ci`: `none` *(default)*, `github`, or `gitlab`
- `--skills`: `global` *(default for solo)*, `project` *(recommended for multi-dev teams — commits `.agents/skills/` so teammates never need to clone this repo)*, or `none`

Then fill in the verification levels in `<target>/AGENTS.md` and commit.

---

## Families of Projects (Shared Org or Product-Family Layer)

Keep this core kit generic. Rules shared by a family of projects live in a small **family repository**, mounted as a **git submodule at the same path in every project** (e.g. `sdd/<family>/`). Updating the family layer is then an ordinary submodule bump; no sync scripts or extra version pins are needed.

```text
<family>-sdd/                     # own repo, mounted in each project at sdd/<family>/
├── AGENTS.<family>.md            # family rules (constitution)
├── presets/<family>.yaml         # self-contained preset: copy of a core preset + family rules
└── skills/<family>-<name>/       # family skills, listed by path in AGENTS.<family>.md
```

- **Rules:** each project's `AGENTS.md` keeps its own content and adds one line: *"Before any task, also read and follow `sdd/<family>/AGENTS.<family>.md`."* (`AGENTS.md` has no include mechanism.)
- **Preset:** OpenSpec presets do not compose (a change uses exactly one preset), so the family preset is a full copy of `sdd-core` or `sdd-strict` plus the family rules. Record the source in its first line, e.g. `# copied from openspec-sdd-kit presets/sdd-strict.yaml @ v1.1.0`. When upgrading, port upstream changes with `git diff v1.1.0..v1.2.0 -- presets/sdd-strict.yaml`.
- **Onboard a project:**
  ```bash
  git submodule add <family-sdd-repo-url> sdd/<family>
  python3 /path/to/openspec-sdd-kit/scripts/init_project.py --target . \
    --preset <family> --preset-source sdd/<family> --skills project
  ```
  OpenSpec records the preset as `path: ../sdd/<family>`, so it is pinned by the submodule commit and works in every clone and in CI (`--ci` enables submodule checkout in the CI template; a private submodule also needs a CI token with read access).
- **Project-specific rules** go under `rules:` / `context:` in the project's `openspec/config.yaml`; they are appended to whichever preset a change uses.

---

## Verify This Kit
```bash
python3 scripts/verify_kit.py
```
