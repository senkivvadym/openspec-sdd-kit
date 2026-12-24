# Execution Patterns, Brownfield Archaeology & Agent Orchestration

This guide distills field-tested execution patterns that layer cleanly on top of OpenSpec (`v2.4.1`) and `agentskills.io` — whether you work solo interactively, switch machines mid-feature, or run bounded autonomous passes.

---

## 1. The 5-Discipline AI Delivery Stack

Reliable AI engineering combines five interlocking layers:

1. **Spec-Driven Development (OpenSpec):** Observable behavioral contracts (`openspec/specs/` and `changes/`) locked before editing code or deliverables.
2. **Context Engineering:** 3-tier progressive disclosure (`AGENTS.md` <120 lines → `openspec/` specs & changes → on-demand `skills/` & `references/`), fresh session resets at phase boundaries, and `.scratch/` offloading.
3. **Harness Engineering (`Agent = Model + Harness`):** Deterministic gates (`openspec validate --strict`, warnings-as-errors builds, unit tests, static analysis, container sandboxing, and pre-tool hooks) — never rely on prompt faith alone.
4. **Eval / Verification-Driven Development (`evals/`):** Binary Must-Pass checks + anchored 1–5 rubrics + golden trap cases for subjective deliverables and LLM-driven features (`templates/specs/eval-rubric.template.md`).
5. **Compound Engineering (`Plan -> Execute -> Verify -> Compound`):** Spend 2–5 minutes after every Tier M/L archive promoting mistakes into the highest-leverage layer (test/linter first → `AGENTS.md` invariant → preset rule → skill).

---

## 2. Brownfield "Strangler-Fig" Archaeology

Never reverse-engineer specs for an entire legacy codebase upfront ("Touch It -> Spec It"):

1. **Day 1:** Run `init_project.py` + `bootstrap-agents` to capture verified build/test commands and **Known Landmines / Do-Not-Touch** zones in `AGENTS.md`.
2. **Scoped Read-Only Archaeology:** When modifying a high-risk legacy module (wire protocol, bootloader, billing engine), use `templates/specs/legacy-baseline-spec.template.md`:
   - Document observed behavior (`B1..Bn`) with exact `file:line` citations.
   - Explicitly list **Load-Bearing Quirks (DO NOT "CLEAN UP")** so agents never "fix" behavior downstream partners depend on.
   - Flag suspicious or contradictory code as `[NEEDS HUMAN CONFIRMATION]`.
3. **Characterization Safety Net:** Add golden-master / characterization tests locking down `B1..Bn` on untouched code first.
4. **Baseline -> Delta:** Archive the verified baseline into `openspec/specs/<capability>/spec.md`, then propose your behavioral change as a clean delta on top.

---

## 3. Execution Escalation Ladder (Pick the Simplest Pattern That Fits)

| Pattern | When to Use | Mechanics |
|---|---|---|
| **1. Single-Agent Fresh Resets** *(~80% default)* | Standard Tier M features & briefs | Reset context between `propose`, `apply`, and `review`. Disk artifacts (`openspec/`, `PROGRESS.md`, Git) are the sole bridge. |
| **2. Evaluator-Optimizer** | High-risk code, embedded safety, executive briefs | Implementer submits diff; fresh read-only reviewer (`sdd-change-review` / `non-sw-review`, ideally different model) critiques; max **3** fix cycles before escalating to human. |
| **3. Red-Green Isolation** | Defeating test reward-hacking | Session A writes failing tests strictly from delta spec scenarios (Red); Session B implements minimal code to pass (Green) without weakening assertions. |
| **4. Bounded Autonomous Loop** | Well-specified Tier M/L tasks while away | Isolated Git worktree (`auto/<slug>`), hardened container, hard `--max-turns` + retry + timeout caps, commits to draft branch/PR only, writes `PROGRESS.md` on stop. |
| **5. Parallel Worktrees** | Disjoint multi-module work | One Git worktree per independent OpenSpec change with strictly non-overlapping file ownership; merge sequentially and run full harness after each merge. |

---

## 4. Three Human Choke Points & Model Routing

Keep humans at the highest-leverage gates and route models intentionally:
- **Gate 1 (Post-Clarify):** Approve `proposal.md` + delta `specs/` after all `## Open Questions` are resolved *(strongest reasoning model)*.
- **Gate 2 (Post-Plan/Design):** Approve `design.md` + `tasks.md` *(strongest reasoning model)*.
- **Execution (`apply`):** Fast, tool-fluent coding model burning through scoped Red-Green pairs in fresh context.
- **Gate 3 (Pre-Archive):** Independent read-only review (`sdd-change-review` / `non-sw-review`, *strongest reasoning/cross-model*) + human diff sign-off before `archive` & Compound step.

---

## 5. Multi-Session & Cross-Machine Handoff (`PROGRESS.md`)

Before resetting a long session, switching laptops, or pausing an autonomous run:
1. Invoke the **`session-handoff`** skill to save `<80` lines to `openspec/changes/<change-name>/PROGRESS.md` (completed tasks + commit SHAs + harness status, tactical gotchas, STOP boundary, exact 2–4 startup files).
2. Commit and push your feature branch (`feat/<change-name>`).
3. On the next session (or second machine), pull the branch and start cleanly from `PROGRESS.md` + `openspec instructions apply --change <change-name> --json`.
4. Delete `PROGRESS.md` when archiving the change.
