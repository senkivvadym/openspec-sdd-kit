# Shared Engineering Skills (`agentskills.io`)

Reusable, stack-agnostic skills authored to the **[Agent Skills open spec (`agentskills.io`)](https://agentskills.io)**. See [`docs/AGENT_SKILLS_GUIDE.md`](../docs/AGENT_SKILLS_GUIDE.md) for authoring rules, distribution, and security guidelines.

| Skill | Purpose | On-Demand Assets |
|---|---|---|
| [`sdd-change-review/`](sdd-change-review/SKILL.md) | Fresh read-only review of an active change's `git diff` vs. delta specs & `AGENTS.md` once its code tasks are complete (supersedes `openspec-verify-change`). | — (loads a project checklist named in `AGENTS.md`, if any) |
| [`spec-drift-check/`](spec-drift-check/SKILL.md) | Read-only check comparing living `openspec/specs/` against current code and git history. | — |

## Routing Sanity Matrix

| User Request / Event | Should Trigger | Should NOT Trigger |
|---|---|---|
| "The code tasks are done, review my active change" | `sdd-change-review` | `spec-drift-check`, `openspec-verify-change` |
| "Did teammates' recent commits drift from `openspec/specs/uart`?" | `spec-drift-check` | `sdd-change-review` |
| "Audit this change for zero-heap and boundary bugs" | `sdd-change-review` (+ project checklist from `AGENTS.md`) | `spec-drift-check` |
| "Fix the failing unit test in `src/codec.cpp`" | *(neither — normal edit / `apply`)* | `sdd-change-review`, `spec-drift-check` |
| "Check critical living specs before firmware release" | `spec-drift-check` | `sdd-change-review` |
