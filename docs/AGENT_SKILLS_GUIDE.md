# Agent Skills Guide (`agentskills.io`)

This guide defines how individuals and teams author, validate, version, and share **Agent Skills** alongside **OpenSpec** (`v2.4.x`) and **`AGENTS.md`**.

---

## 1. Is `agentskills.io` the Right Standard?

**Yes.** The **[Agent Skills open specification (`agentskills.io`)](https://agentskills.io)** is the current cross-tool open standard for packaging reusable agent procedures.

- **Why standardize on it:** OpenSpec v2.x itself migrated away from custom slash commands (`/opsx:*`) onto standard `.agents/skills/` folders following `agentskills.io`, and major coding agents (Antigravity, Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, etc.) support `SKILL.md` discovery natively.
- **What it replaces:** Fragile, vendor-locked prompt files (`.cursorrules`, tool-specific custom commands, copy-pasted chat prompts) that fragment teams using mixed IDEs/agents.

---

## 2. The 4-Pillar Boundary (Zero Overlap)

Keep each customization mechanism in its exact lane so rules never bloat or contradict each other:

| Mechanism | Role | Loaded When | Put Here | Do **NOT** Put Here |
|---|---|---|---|---|
| **`AGENTS.md`** | Always-on repo laws & build/test harness | Every session (including Tier S) | Domain invariants (zero-heap, ISR/thread rules, `SAFETY:`), build/test commands, Tier S/M/L routing | Long step-by-step audit procedures or multi-page checklists |
| **Agent Skills (`SKILL.md`, `agentskills.io`)** | On-demand procedural playbooks | Progressively (only when triggered) | Repeatable multi-step workflows (adversarial review, drift audit, clarify gate, HIL flashing, protocol fuzzing) | Repo-specific invariants that must always hold |
| **OpenSpec (`openspec/`)** | Living behavioral contracts & change DAGs | During Tier M/L SDD work | Observable system requirements (`specs/`), active change deltas (`changes/`), workflow rules & lifecycle hooks (`config.yaml` / `presets/`) | Copies of `AGENTS.md` or general skill playbooks |
| **MCP Servers** | Live external tool / API connectivity | When tool calls are needed | Issue trackers, CI/CD APIs, lab/HIL rigs, live docs/databases | Static coding guidelines or markdown procedures |

---

## 3. Progressive Disclosure & Context Budget

`agentskills.io` uses a **3-tier progressive disclosure** architecture so teams can accumulate dozens of compound skills without bloating every prompt:

```text
<skill-name>/
├── SKILL.md            # Tier 1: YAML frontmatter (~50-100 tokens at startup)
│                       # Tier 2: Core procedure (<500 lines, ideally 50-150 lines; loaded on activation)
├── references/         # Tier 3: Optional deep checklists, schemas, stack overlays (loaded on demand)
├── scripts/            # Tier 3: Optional deterministic helper scripts (run without dumping logic into context)
└── assets/             # Tier 3: Optional templates, fixtures, or static files
```

### Best Practices for Authoring `SKILL.md`
1. **Strict frontmatter (`agentskills.io` spec):**
   - `name` *(required)*: 1–64 chars, lowercase `a-z`, `0-9`, and single hyphens (`^[a-z0-9]+(-[a-z0-9]+)*$`). **Must match the parent folder name exactly.**
   - `description` *(required)*: 1–1024 chars, written in the **third person**. This is the agent's router — include both:
     - **Positive triggers:** exact situations where the skill SHOULD fire (*"Use before archiving a Tier M/L OpenSpec change..."*).
     - **Negative triggers:** adjacent situations where it MUST NOT fire (*"Do not use to edit code or audit living specs..."*).
   - `license`, `compatibility`, `metadata` *(optional)*: keep minimal (`author`, `version`).
   - `allowed-tools` *(optional, experimental)*: declare least-privilege tool intent (e.g., `Read Glob Grep` for read-only reviewers) and restate the read-only rule in the body for tools that do not enforce the field yet.
2. **Keep `SKILL.md` lean:** Target **50–150 lines** (hard ceiling: 500 lines). Move stack-specific tables, long examples, and edge-case matrices into `references/` and link them via relative markdown links (`[references/stack-checklists.md](references/stack-checklists.md)`).
3. **Prefer scripts for deterministic checks:** If a step is mechanical (checksum math, YAML validation, memory-map parsing), put a small script in `scripts/` rather than asking an LLM to eyeball it.
4. **Curate installed skills:** Every installed skill adds its `name` + `description` to startup context. Remove unused/overlapping skills periodically so routing stays sharp.

---

## 4. Storage Scopes & Team Consistency

Separate **OpenSpec's generated runner skills** from **your team's compound skills**:

| Skill Category | Recommended Scope | How Teams Stay Consistent |
|---|---|---|
| **OpenSpec built-in skills** (`openspec`, `openspec-propose`, `openspec-apply-change`, etc.) | **Global** (`openspec init --tools <id> --scope global`) | Pin the `openspec` CLI binary version (`v2.4.1`) in devcontainers/install scripts. *(Use `--scope project` only if hosted cloud coding agents require in-repo skills.)* |
| **Repo-specific custom skills** (e.g., board flashing, custom simulator rig) | **In-repo** (`.agents/skills/<skill-name>/SKILL.md`) | Committed alongside source code in the repository. Coexists cleanly with OpenSpec because OpenSpec only manages its own `openspec-*` folders. |
| **Org-wide / family-of-projects skills** (e.g., `code-review`, `spec-drift-check`) | **Central SDD Kit Git Repo** (`skills/<skill-name>/`) synced at a **pinned Git tag/SHA** | Distribute via `scripts/init_project.py` or `templates/scripts/sync_skills.py` into either `.agents/skills/` (per-repo, cloud-agent safe) or `~/.agents/skills/` (global, zero repo noise). |

> [!TIP]
> **Cross-tool discovery note (mixed teams with Claude Code):** `.agents/skills/` (project-local) and `~/.agents/skills/` (user-global) are the universal discovery roots across modern `agentskills.io`-compliant agents. For mixed teams that include **Claude Code** (which prioritizes `CLAUDE.md` over `AGENTS.md` if present and reads `.claude/skills/`), avoid brittle filesystem symlinks — instead pass `--claude-shim` (creates a 1-line `CLAUDE.md` containing `@AGENTS.md`) and `--also-claude` (mirrors synced skills into `.claude/skills/` alongside `.agents/skills/`) when running `scripts/init_project.py` or `templates/scripts/sync_skills.py`.

---

## 5. The Compound Engineering Promotion Loop

When a defect is caught in code review, CI, or hardware bring-up, decide **once** where the lesson belongs — never copy it into three places:

1. **Can a compiler, linter, or unit test catch it mechanically?**
   → Add a compiler flag (`-Wconversion`, `clippy`), static analyzer rule, or regression test **first**.
2. **Is it a short, always-on invariant for this repository?**
   → Add **one crisp bullet** to `AGENTS.md`.
3. **Is it a workflow/artifact rule across OpenSpec changes (e.g., "always document ISR RAM impact in `design.md`")?**
   → Add one rule to `openspec/config.yaml` or the shared **`openspec preset`**.
4. **Is it a repeatable multi-step inspection or procedure used occasionally?**
   → Add or refine a **Skill** (`SKILL.md` + `references/`) following `agentskills.io`.

---

## 6. Security & Supply-Chain Hygiene

Treat agent skills — especially third-party skills — with the same rigor as executable build dependencies:

- **Pin by Git tag or commit SHA:** Never auto-sync skills from a floating external branch in corporate repositories.
- **Audit before adopting:** Review both `SKILL.md` prose (for prompt-injection or silent-exfiltration instructions) and any bundled `scripts/` before installing.
- **Least privilege:** Read-only audit/review skills must explicitly forbid mutating files or running destructive commands.
- **Validate in CI:** Run `python3 scripts/verify_kit.py` on every PR modifying `skills/` to enforce `agentskills.io` frontmatter rules, naming, line budgets, and intact relative links.
