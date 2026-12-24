# OpenSpec Spec-Driven Development (SDD) Playbook

> **Target baseline:** OpenSpec standalone CLI **`v2.4.1`** (native binary, zero Node.js dependency) + **[Agent Skills open standard (`agentskills.io`)](https://agentskills.io)**.
> Designed to be **stack- and language-agnostic** — works equally well for bare-metal/multi-MCU embedded C/C++, Qt desktop applications, Rust crates, backend services, or mixed-stack families of projects.

---

## 1. Core Principles

1. **One spec engine per project:** OpenSpec owns 100% of specs and active changes (`openspec/` or an external `openspec store`). Never maintain a second parallel `specs/` or `docs/requirements/` tree.
2. **Strict separation of ownership (zero duplication):**
   - `AGENTS.md` owns **always-on engineering laws & build/test commands** (applies even when OpenSpec is bypassed).
   - `openspec/config.yaml` (and linked `presets/*.yaml`) owns **SDD workflow rules, artifact constraints, and lifecycle hooks**.
   - `openspec/specs/` owns **living behavioral truth** (observable contracts, never internal implementation steps).
   - `skills/` (`agentskills.io`) owns **on-demand procedural playbooks** (loaded via progressive disclosure).
3. **Brownfield-first, organic growth:** Never reverse-engineer specs for an entire legacy codebase upfront. Living specs grow *only* where you actively change or verify behavior.
4. **Deterministic verification over prompt faith:** Specs and AI workflows are backed by hard mechanical gates (`openspec validate --strict`, compiler warnings-as-errors, automated unit/host tests, and fresh read-only review).

---

## 2. When to Use What

### 2.1 Work Sizing (Tier S / M / L)

Right-size ceremony to the blast radius of the change:

| Tier | Typical Scope | Use OpenSpec? | Required Workflow |
|---|---|---|---|
| **Tier S** | Typo, comment, build-flag tweak, obvious single-file bugfix with **no behavioral contract change** | **No (bypass)** | Edit directly under `AGENTS.md` guardrails → run build & test harness. |
| **Tier M** | New feature, behavioral contract change, protocol/API/IPC modification, multi-module refactor | **Yes** | `explore` (+ drift check) → `propose` → `validate --strict` → **Spec Check** → Red-Green `apply` → **Fresh Read-Only Code Review** → `archive`. *(For non-behavioral multi-file refactors/infra, set `skip_specs: true` in `.openspec.yaml`.)* |
| **Tier L** | Multi-session feature, major architecture change, cross-subsystem/multi-target overhaul | **Yes** | Same as Tier M; keep fresh-session handoff notes inside `openspec/changes/<name>/tasks.md` (or a git-ignored `PROGRESS.md`), and use `sync` mid-flight if long-lived. |

### 2.2 Repository Topology (Pick per Project — Don't Lock Into One)

```mermaid
flowchart TD
    Q1["Does one feature routinely span 2+ separate Git repos?"]
    Q1 -- "No (single repo, even multi-MCU/multi-target)" --> Q2["Can you commit openspec/ into this repo?"]
    Q1 -- "Yes (e.g., FW repo + companion app repo)" --> C["Pattern C: External openspec store + local workset"]
    Q2 -- "No (stealth trial or restricted repo)" --> D["Pattern D: External local --store or .git/info/exclude"]
    Q2 -- "Yes" --> Q3["Shares contracts or SDD rules with a family of projects?"]
    Q3 -- "No (standalone project)" --> A["Pattern A: In-repo openspec/"]
    Q3 -- "Yes (product family / platform)" --> B["Pattern B: In-repo openspec/ + references: + openspec preset"]
```

| Pattern | Best For | Where `openspec/` Lives | Trade-Off |
|---|---|---|---|
| **A. In-Repo `openspec/`** *(default)* | Single-device repo (including multi-MCU/multi-target firmware), single desktop/Qt app, standalone library/service | Inside the code repo | Lowest friction: 1 PR = code + tests + spec delta. |
| **B. In-Repo + `references:` + `preset`** | Family of projects sharing common platform/HAL/protocol specs or company-wide SDD rules | Local `openspec/` per repo + read-only links (`references:`) + SHA-pinned `openspec preset` | Projects stay independent while sharing authoritative contracts & workflow rules. |
| **C. External Store (`openspec store`) + `workset`** | One product split across multiple Git repos where features change both together | Dedicated planning Git repo (`store`); code repos keep config-only `openspec/config.yaml` | Clean cross-repo changes, but requires coordinating 2 Git histories (code PR + store PR). |
| **D. Stealth / Trial Mode** | Evaluating SDD before team buy-in, or restricted external repos | External local store (`--store <id>`) or `.git/info/exclude` | Zero footprint in target repo; promote later by copying `openspec/` into the repo. |

> **Multi-target / multi-MCU single-device repos:** Keep **Pattern A** (one in-repo `openspec/`). Organize `openspec/specs/` by **behavioral boundary**, not source directory mirrors — e.g., cross-target contracts (`specs/ipc-protocol/`, `specs/power-states/`) alongside target-specific specs (`specs/mcu-main-control/`, `specs/coproc-radio/`, `specs/bootloader/`). One atomic PR updates all affected targets and specs together.

### 2.3 Pattern B & Pattern C Commands (Shared Platform Specs & Parallel Worktrees)
- **Pattern B (Family of projects sharing upstream platform/HAL specs):**
  1. Create & push the shared store once: `openspec store setup shared-platform --path ~/specs/shared-platform --remote <git-url>`
  2. Reference it in each project's `openspec/config.yaml` (include `remote:` so `openspec doctor` tells teammates where to clone it):
     ```yaml
     references:
       - id: shared-platform
         remote: https://github.com/<org>/shared-platform-specs.git
     ```
  3. On each teammate's machine: `git clone <git-url> ~/specs/shared-platform && openspec store register ~/specs/shared-platform --id shared-platform && openspec doctor`
  4. *(Important)* OpenSpec never auto-pulls referenced stores — run `git pull` in `~/specs/shared-platform` when upstream contracts update, and bump linked presets intentionally with `openspec preset update`.
- **Parallel agents / Git worktrees (Pattern C external stores):** When running parallel agents across Git worktrees backed by an external store, configure `store: { id: <store-id>, checkout: dedicated }` in `openspec/config.yaml` and bind per worktree with `openspec store bind <path>`.

---

## 3. Filesystem Structure & Ownership Boundaries

```text
<project-repo>/
├── AGENTS.md                        # Always-on engineering guardrails, build/test commands, Tier S/M/L rules
├── PROGRESS.md                      # Optional, ephemeral (Tier L multi-session handoffs only; delete after archive)
├── .agents/
│   └── skills/                      # Repo-specific (or repo-synced) custom skills following agentskills.io
│       └── <custom-skill>/
│           ├── SKILL.md
│           └── references/          # Optional progressive-disclosure checklists/docs
└── openspec/
    ├── config.yaml                  # Preset link (or standalone config) + minimal context pointer + references
    ├── specs/                       # Living source of truth (current system behavior)
    │   └── <capability>/
    │       └── spec.md
    └── changes/                     # Active in-flight Tier M/L changes
        ├── <change-name>/
        │   ├── .openspec.yaml       # CLI-managed metadata
        │   ├── proposal.md          # Intent, scope, explicit Out of Scope
        │   ├── design.md            # Architecture, resource/timing/threading impact, Resolved Decisions
        │   ├── tasks.md             # Ordered Red-Green implementation checklist
        │   ├── verification.md      # [HIL]/[manual] checks, if any: done, failed or skipped
        │   └── specs/
        │       └── <capability>/
        │           └── spec.md      # Delta spec (ADDED / MODIFIED / REMOVED)
        └── archive/
            └── YYYY-MM-DD-<name>/   # Completed change audit trail

<machine-global (not committed to project repos)>
├── <bin-dir>/openspec               # Pinned standalone binary (v2.4.1)
├── <user-config>/openspec/config.json   # Global profile, telemetry setting, registered stores
└── ~/.agents/skills/
    ├── openspec-*                   # OpenSpec's built-in runner skills (--scope global)
    └── <org-synced-skills>/         # Optional globally synced kit skills (via sync_skills.py)
```

Ready-to-use starters live under [`templates/`](../templates/):
- `templates/agents/AGENTS.base.md` (stack-agnostic software base with `## Workflow Overrides`) and `templates/agents/AGENTS.non-sw.md` (non-software knowledge-work constitution)
- `templates/specs/` (`legacy-baseline-spec`, `eval-rubric`, `handoff-progress`, `adr`)
- `templates/openspec/config.preset.yaml` and `config.standalone.yaml`
- `templates/ci/github-actions-openspec.yml` and `gitlab-ci-openspec.yml`
- `templates/scripts/sync_skills.py` (stdlib-only Python 3.9+)

See also [`docs/NON_SWE_GUIDE.md`](NON_SWE_GUIDE.md) for knowledge-work deliverables (`sdd-non-sw`) and [`docs/EXECUTION_PATTERNS.md`](EXECUTION_PATTERNS.md) for brownfield archaeology, execution patterns, and multi-session handoffs.

---

## 4. How to Start (Day-0 Onboarding)

### 4.1 Machine / Container Setup (Pinned Binary)
Pin the exact OpenSpec release with OpenSpec's official installer (handles Windows/macOS/Linux including Alpine musl, and verifies the release's `SHA256SUMS`), disable telemetry, and install OpenSpec's built-in runner skills globally once per machine:
  ```bash
  # Linux / macOS (official installer: pinned version, SHA256SUMS verified)
  curl -fsSL https://openspec.dev/cli/install.sh | OPENSPEC_VERSION=v2.4.1 sh
  # Windows (PowerShell)
  $env:OPENSPEC_VERSION = "v2.4.1"; irm https://openspec.dev/cli/install.ps1 | iex
  
  openspec config set telemetry.enabled false   # or export OPENSPEC_TELEMETRY=0
  openspec init --tools <your-tool-id> --scope global
  ```
- Upgrade later with `openspec install <version>`; bake the same commands into devcontainers/Dockerfiles.
  *(Use `--scope project` **only** if hosted cloud coding agents must read skills from inside the checked-out repository.)*
- Sync shared kit skills (from a pinned Git tag/commit) via `templates/scripts/sync_skills.py`.

### 4.2 Starting a Greenfield or Brownfield Project (Automated — Recommended)
Use the single cross-platform onboarding script (`scripts/init_project.py`, stdlib-only Python 3.9+) to eliminate manual file copying and missed setup steps:

```bash
# Shared team repo (links remote preset URL + commit SHA):
python3 scripts/init_project.py \
  --target /path/to/my-device-fw \
  --preset sdd-strict \
  --preset-source https://github.com/<org>/openspec-sdd-kit.git \
  --ci github \
  --skills global

# Solo or self-contained repo:
python3 scripts/init_project.py --target /path/to/my-app --preset standalone
```

What `init_project.py` automates safely (never overwriting an existing `AGENTS.md` or `openspec/config.yaml` unless `--force`):
1. Runs `openspec init --tools <tools>` (if `openspec/` does not already exist).
2. Links `sdd-core` or `sdd-strict` via `openspec preset add` (or copies `config.standalone.yaml` when `--preset standalone`) and adds the 1-line `Follow AGENTS.md...` context pointer.
3. Generates a stack-agnostic `AGENTS.md` from `AGENTS.base.md` (add your stack/domain rules to it).
4. Optionally installs path-filtered CI (`github` or `gitlab`) and syncs shared skills (`global` or `project`).
5. Runs `openspec validate --all --strict --json` and `openspec lifecycle actions` to verify the setup immediately.

After running `init_project.py`, fill in the verification levels your repo actually has (build, automated tests, `[HIL]`, `[manual]`) in `AGENTS.md` and commit the Day-0 scaffolding.

### 4.3 Brownfield First-Change Strategy
1. **Do NOT spec the existing codebase upfront.** Run `init_project.py` (Section 4.2) and commit the lightweight Day-0 scaffolding.
2. When starting your first real task on module `X`, begin in **`explore`** (strictly read-only): map public interfaces, invariants, tests, and recent git history for that slice only.
3. Choose one of two entry patterns for an unspecced legacy capability:
   - **Touch-and-spec (default):** Draft the change proposal + delta spec capturing the relevant contract for capability `X` and your behavioral delta. Archiving brings `X` into `openspec/specs/`.
   - **Baseline-first (high-risk/safety-critical modules — e.g., bootloader, wire protocol, state machine):** First create a small spec-only change describing *current verified behavior* against existing code & tests → archive it → then propose your behavioral modification as a clean delta on top.

### 4.4 Starting in Stealth Mode (Zero Repo Footprint)
1. **Quick local stealth inside an existing repo (`.git/info/exclude`):**
   ```bash
   python3 scripts/init_project.py --target /path/to/client-repo --preset standalone --local
   ```
   Appends `openspec/`, `AGENTS.md`, `.agents/skills/`, and `PROGRESS.md` to `.git/info/exclude` so `git status` stays completely clean.
2. **External local Git-backed store (keeps files completely outside the repo):**
   - Keep OpenSpec runner skills **global** (`--scope global`).
   - Create an external store: `openspec store setup trial-proj --path ~/openspec-local/trial-proj`
   - Run CLI commands with `--store trial-proj` (and optionally open code repo + store together via `openspec workset create/open`).
   - **Promote later when ready:** Copy the store's `openspec/` folder into the code repo and commit it.

---

## 5. Day-to-Day Workflow (Moving Forward on an Existing Setup)

```mermaid
flowchart LR
    A["1. Explore + Drift Check (read-only)"] --> B["2. Propose (proposal, delta specs, design, tasks)"]
    B --> C["3. Validate --strict + Clarify Gate"]
    C -- "Ambiguity found" --> B
    C -- "Resolved" --> D["4. Red-Green Apply (1 pair at a time)"]
    D --> E["5. Harness Gate (build -Werror + tests)"]
    E -- "Fail" --> D
    E -- "Pass" --> F["6. Fresh Read-Only Review"]
    F -- "Critical/High" --> D
    F -- "Clean" --> G["7. HIL / manual checks: done or skipped"]
    G -- "Failed" --> D
    G -- "Closed" --> P["8. Pull request"]
    P -- "Changes requested" --> D
    P -- "Approved" --> H["9. Archive as last commit, then merge"]
```

1. **Explore & Just-in-Time Drift Check (Read-Only):**
   - Investigate the affected code slice before writing files.
   - If touching an existing living spec `openspec/specs/<cap>/spec.md`, check recent non-SDD commits (or invoke the `spec-drift-check` skill):
     ```bash
     git log -n 1 --format="%ci" -- openspec/specs/<cap>/spec.md
     git log --since="<that-date>" --stat -- <relevant-src-paths>
     ```
2. **Propose (`openspec new change <kebab-name>`):**
   - Complete the `spec-driven` DAG: `proposal.md` → delta `specs/<cap>/spec.md` (`ADDED` / `MODIFIED` / `REMOVED`) → `design.md` → `tasks.md` (Red-Green pairs), plus `verification.md` for `[HIL]`/`[manual]` checks.
   - Check progress anytime with `openspec status --change <name>`.
3. **Spec Check & Clarify Gate (`change.apply.before` → `spec-check`):**
   - Run `openspec validate <name> --strict --json`.
   - Resolve every `## Open Questions` entry and update spec/design markdown **before editing any source file**.
4. **Red-Green Apply (`openspec instructions apply --change <name> --json`):**
   - Work through `tasks.md` one Red-Green pair at a time: add failing tests directly from delta spec scenarios → confirm **Red** → implement minimal code → confirm **Green** → check off `[x]`.
   - **Mid-flight pivot:** Update delta specs/design/tasks first (`update` workflow), re-validate `--strict`, then resume `apply`.
   - **Tier L multi-session handoff:** Record completed tasks, branch/test state, and exact next task in `openspec/changes/<name>/tasks.md` (or a git-ignored `PROGRESS.md`) before closing the session; resume fresh from `openspec instructions apply --change <name> --json`.
5. **Build & Test Gate (`change.apply.completed` → `run-tests`):**
   - Run the Build (warnings-as-errors) and Test commands declared in `AGENTS.md`.
6. **Fresh Read-Only Code Review (`change.apply.completed` → `code-review`):**
   - Spawn a **fresh read-only reviewer** (separate subagent or clean session with no edit tools) using the `sdd-change-review` skill to audit `git diff` against delta specs and `AGENTS.md`. *(Supersedes OpenSpec's built-in `openspec-verify-change` when enabled so you don't double-run overlapping reviews.)*
   - Fix all Critical/High findings (and worthwhile Medium boundary/safety catches), adding each fix as a task to `tasks.md`, then repeat every `change.apply.completed` action on the new diff.
7. **Hardware & Manual Checks (`verification.md`):**
   - They are not in `tasks.md` because OpenSpec has no hook between "code done" and "all tasks done": build, tests and review must run before anyone spends time on a bench, and a skipped check must not look like a passed one.
   - Each check ends as `done` or, by explicit decision of the user, `skipped` (reason, who, what stays unverified). A failed check adds a fix task to `tasks.md`; steps 4 to 6 then repeat for the new diff.
   - Validation by a separate team is outside this workflow and does not hold up the archive.
   - `sdd-strict` checks this file and the reviewed commit before archiving (`change.archive.before` → `final-check`). OpenSpec itself does not validate `verification.md`.
8. **Pull Request:**
   - Open it before archiving: the reviewer can still ask for changes or refuse a skipped check, and an archived change is not edited any more.
   - Never rebase or squash the branch: `review.md` and `verification.md` refer to commits by hash. Update it by merging the base branch into it.
9. **Archive / Sync (last commit, after approval), then merge with a merge commit:**
   - **Long-lived Tier L change not ready to close?** Use the `sync` workflow (`openspec-sync-specs`) to fold completed deltas into `openspec/specs/` while keeping the change active.
   - **Completed change?** Archive via the **archive skill** (`openspec-archive-change`, preferred for complex prose merges) or `openspec archive <name> --yes`.
   - Verify post-archive health:
     ```bash
     openspec validate --all --strict --json
     openspec validate --all --strict --archived --json
     ```
   - Remove `PROGRESS.md` if used.

---

## 6. Git, PR & CI Strategy

### 6.1 What to Commit vs. Keep Local

| Artifact | Commit to Project Repo? | Notes |
|---|---|---|
| `AGENTS.md` | **Yes** | Core repo contract for humans & all AI tools. |
| `openspec/config.yaml`, `openspec/specs/`, `openspec/changes/` | **Yes** (Patterns A & B) | For Pattern C, code repos commit *only* `openspec/config.yaml`; specs/changes live in the store repo. |
| `.agents/skills/<custom-skill>/` | **Yes** (repo-specific or repo-pinned org skills) | Follows `agentskills.io`. Never commit unpinned third-party skills. |
| OpenSpec built-in `openspec-*` skills | **No** (keep `--scope global`) | Exception: commit `--scope project` if hosted cloud coding agents require them. |
| `PROGRESS.md` | **No** (or delete before merge) | Ephemeral session handoff; list it in the project's `.gitignore`. |
| `openspec workset` files | **No** | Purely local machine paths. |

### 6.2 Path-Filtered CI Gates (Never Block Non-SDD Teammates)
Use `templates/ci/github-actions-openspec.yml` or `gitlab-ci-openspec.yml` to run:
```bash
openspec validate --all --strict --json
openspec validate --all --strict --archived --json
```
**only when a PR modifies `openspec/**`**. SDD PRs stay strictly validated while colleagues committing direct `src/` fixes are never blocked.

> **Branch Protection & Private Presets:** On GitHub, do **not** mark a `paths:`-filtered job as a Required Status Check (otherwise non-SDD PRs touching only `src/` will wait forever for a check that never fires). If your preset repo is private, uncomment the read-only Git auth line included in both CI templates.

### 6.3 Managing Drift in Mixed Teams
1. **Just-in-time drift check** during `explore` before proposing a change on an existing capability.
2. **Pre-release read-only drift check** (`spec-drift-check` skill) *only* on high-risk living specs (protocols, safety invariants, bootloaders, public APIs). Human decides whether code or spec is authoritative.

---

## 7. Team & Cross-Team Consistency Architecture

Even when teammates use different AI coding agents and model providers across multiple projects, consistency is enforced by **four locked layers**:

| Layer | Mechanism | Shared Via | Analog |
|---|---|---|---|
| **1. Tooling Driver** | Pinned `openspec` binary (`v2.4.1`) + global `openspec-*` runner skills | official installer (`OPENSPEC_VERSION`) / devcontainer / Dockerfile | Pinned `cmake` / `cargo` binary |
| **2. Workflow Contract** | `openspec/config.yaml` + SHA-pinned **`openspec preset`** (`sdd-core` / `sdd-strict`) | Committed in repo + this `openspec-sdd-kit` repo | Shared build/lint presets |
| **3. Compound Knowledge** | `AGENTS.md` + living `openspec/specs/` + versioned **`agentskills.io`** skills | Committed in repo + pinned tag sync from `skills/` | Shared internal libraries |
| **4. Objective Gate** | Warnings-as-errors build, automated tests, `openspec validate --strict`, CI | Committed harness + path-filtered CI | Automated test suite |

**Families of projects:** add a small family repository, mounted as a submodule at the same path in every project (README: *Families of Projects*). It owns the family preset (linked by repo-relative path), the family rules (referenced from each project's `AGENTS.md`), and family skills; each project keeps its own specs.

See [`docs/AGENT_SKILLS_GUIDE.md`](AGENT_SKILLS_GUIDE.md) for the complete `agentskills.io` authoring standard, progressive disclosure rules, compound promotion loop, and security hygiene.

---

## 8. Field-Tested Gotchas & Anti-Patterns (`v2.4.1`)

- **Presets do not compose:** A change uses exactly **one** preset (the first linked one, or `openspec new change --preset <name>`); linking two presets does not merge their rules. Project-level `rules:` / `context:` in `openspec/config.yaml` *are* appended on top of the chosen preset. Family layers therefore ship a self-contained copy (see the README section *Families of Projects*).
- **YAML colons in `config.yaml` / `presets/*.yaml` lists:** Any unquoted list item containing `: ` (colon + space) is parsed by YAML as a mapping and **silently ignored** by OpenSpec. Always double-quote rule/guidance strings.
- **Strict scenario formatting:** Scenarios **must** use `#### Scenario: <name>` (exactly 4 `#`s) with both `WHEN`/`GIVEN` and `THEN`. Requirement descriptions over 500 characters fail `validate --strict` (move details into scenarios).
- **Proposal-only pushes fail CI:** strict validation needs at least one delta spec (or `skip_specs: true`). Push once the specs exist.
- **`## Purpose` rule:** Include `## Purpose` (50+ chars) **only** for brand-new capabilities; omit it on deltas for existing capabilities.
- **Complete `MODIFIED` blocks:** Copy the **entire** existing requirement block (header + description + all scenarios) under `## MODIFIED Requirements` before editing — partial blocks lose scenarios on archive.
- **CLI `archive` vs. Archive Skill:** The deterministic CLI spec merger is in maintenance mode; with AI agents, prefer the **archive skill** (`openspec-archive-change`) for complex merges, and always inspect the merged `openspec/specs/` diff.
- **Upgrading OpenSpec across teams:** Bump the pinned CLI version together and preview updates with `openspec update --dry-run` (v2.4+ protects locally edited global skills unless `--force` is passed).
- **Avoid these adoption killers:** Backfilling full legacy repos on Day 1; forcing Tier S fixes through OpenSpec; duplicating `AGENTS.md` into `config.yaml`; putting internal class/file steps inside `specs/`; self-reviewing code in the same agent session.
