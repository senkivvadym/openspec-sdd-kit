# openspec-sdd-kit

A practical, **stack-, tool-, and domain-agnostic** Spec-Driven Development (SDD) kit for **[OpenSpec](https://openspec.dev)** (`v2.4.1`, standalone binary — no Node.js) and the **[Agent Skills open standard (`agentskills.io`)](https://agentskills.io)** across singular projects, families of projects, and both software engineering and non-software knowledge work (briefs, proposals, research reports, policies, SOPs).

All helper scripts are **stdlib-only Python 3.9+** (zero `pip` dependencies, single cross-platform codebase for Windows, macOS, Linux, and CI).

---

## What This Repository Provides

| Path | Purpose |
|---|---|
| [`scripts/init_project.py`](scripts/init_project.py) | **One-command project onboarding:** initializes `openspec/`, links a preset (remote URL, family submodule, or standalone), generates `AGENTS.md` (base or non-SW), supports `--local` stealth mode (`.git/info/exclude`) and `--with-templates`, adds CI (with auto submodule checkout), syncs skills, and verifies the setup. |
| [`docs/OPENSPEC_PLAYBOOK.md`](docs/OPENSPEC_PLAYBOOK.md) | Complete engineering playbook: Tier S/M/L sizing, repo topologies, greenfield/brownfield/stealth onboarding, day-to-day workflow (`verification.md`, PR before archive), Git/CI, drift control, and team consistency. |
| [`docs/NON_SWE_GUIDE.md`](docs/NON_SWE_GUIDE.md) | Knowledge-work SDD guide: `sdd-non-sw` preset, read-only `sources/`, `deliverables/`, `evals/`, 100% source grounding, and `[DATA GAP]` rules. |
| [`docs/EXECUTION_PATTERNS.md`](docs/EXECUTION_PATTERNS.md) | 5-discipline AI stack, brownfield Strangler-Fig archaeology, 6 execution patterns, 3 human gates, model routing, and `PROGRESS.md` handoffs. |
| [`docs/AGENT_SKILLS_GUIDE.md`](docs/AGENT_SKILLS_GUIDE.md) | Best-practice guide to `agentskills.io`: `AGENTS.md` vs. Skill vs. OpenSpec vs. MCP boundaries, progressive disclosure, trigger craft, promotion loop, and security hygiene. |
| [`presets/`](presets/) | Linkable OpenSpec `v2.4+` presets: `sdd-core.yaml`, `sdd-strict.yaml` (with `review.md` & `final-check`), and `sdd-non-sw.yaml` (knowledge work & deliverables). |
| [`skills/`](skills/README.md) | 5 shared, stack-agnostic `agentskills.io` skills (`sdd-change-review`, `non-sw-review`, `spec-drift-check`, `session-handoff`, `bootstrap-agents`). |
| [`templates/`](templates/) | Stack-agnostic `AGENTS.base.md`, `AGENTS.non-sw.md`, `templates/specs/` (`legacy-baseline-spec`, `eval-rubric`, `handoff-progress`, `adr`), OpenSpec starters, path-filtered GitHub/GitLab CI, and `sync_skills.py`. |
| [`scripts/verify_kit.py`](scripts/verify_kit.py) | Cross-platform verification suite testing all skills (`agentskills.io`), live `openspec preset add`, standalone parity, version parity, and end-to-end `init_project.py` (SWE, family submodule, Non-SW, stealth `--local`, idempotency, `--force`). |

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

# Non-software knowledge-work workspace (scaffolds sources/, deliverables/, evals/ + AGENTS.non-sw.md):
python3 scripts/init_project.py \
  --target /path/to/q1-client-brief \
  --preset sdd-non-sw \
  --preset-source https://github.com/<org>/openspec-sdd-kit.git \
  --skills global

# Stealth mode in a shared/client repo (writes .git/info/exclude; zero Git diff):
python3 scripts/init_project.py --target /path/to/client-repo --preset standalone --local

# Solo or self-contained repo (zero dependency on a second Git repo):
python3 scripts/init_project.py --target /path/to/my-app --preset standalone --skills global
```

**Available options:**
- `--preset`: `sdd-core` *(default)*, `sdd-strict`, `sdd-non-sw`, `standalone`, or any preset name available at `--preset-source` (e.g. a family preset)
- `--preset-source`: a Git URL, or a folder **inside the target repo** (e.g. a family-layer submodule; stored repo-relative). Auto-detects `git remote get-url origin` on this kit if omitted (use `--allow-local-preset` only for local offline testing — never commit machine-local paths)
- `--local`: stealth mode for shared/client repos (appends kit paths to `.git/info/exclude`, skips CI files)
- `--with-templates`: copies `templates/specs/*.md` into `<target>/openspec/templates/`
- `--ci`: `none` *(default)*, `github`, or `gitlab`
- `--skills`: `global` *(default for solo)*, `project` *(recommended for multi-dev teams — commits `.agents/skills/` so teammates never need to clone this repo)*, or `none`

Then run the **`bootstrap-agents`** skill (or manually fill in the verification levels in `<target>/AGENTS.md`) and commit.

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
