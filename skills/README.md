# Shared Compound Skills (`agentskills.io`)

All skills in this directory follow the **[Agent Skills open standard (`agentskills.io`)](https://agentskills.io)** and are validated mechanically by `python3 scripts/verify_kit.py`.

| Skill | Purpose | Notes |
|---|---|---|
| [`sdd-change-review/`](sdd-change-review/SKILL.md) | Fresh, read-only 3-dimension code review (`git diff` vs. delta specs, Non-Goals, `verification.md`, and `AGENTS.md`) once code tasks are complete (supersedes `openspec-verify-change`). | Loads a project checklist named in `AGENTS.md`, if any. |
| [`non-sw-review/`](non-sw-review/SKILL.md) | Fresh, read-only deliverable audit checking 100% source grounding against `sources/`, `[DATA GAP]` honesty, confidentiality, Non-Goals, and `evals/` rubrics. | Triggered on `change.apply.completed` by `sdd-non-sw` (saved as `review.md`). |
| [`spec-drift-check/`](spec-drift-check/SKILL.md) | Read-only 4-bucket drift audit comparing living `openspec/specs/` and active changes against current code/deliverables and git history. | Use during `explore` or pre-release. |
| [`session-handoff/`](session-handoff/SKILL.md) | Persists concise `<80`-line `openspec/changes/<change>/PROGRESS.md` with ground-truth git state, tactical gotchas, and next-session startup instructions. | Use for Tier L multi-session work or machine handoffs. |
| [`bootstrap-agents/`](bootstrap-agents/SKILL.md) | Inspects real repo configs to auto-tailor `AGENTS.md` with verified verification commands and brownfield Do-Not-Touch landmines. | Use right after `scripts/init_project.py`. |

## Trigger Routing Quick Check

| User Request / Event | Should Trigger | Should NOT Trigger |
|---|---|---|
| "The code tasks are done, review my active change" | `sdd-change-review` | `spec-drift-check`, `openspec-verify-change` |
| "Audit this client brief against `sources/` and `evals/`" | `non-sw-review` | `sdd-change-review` |
| "Did teammates' recent commits drift from `openspec/specs/uart`?" | `spec-drift-check` | `sdd-change-review` |
| "Save progress before I reset context or switch laptops" | `session-handoff` | `sdd-change-review`, `spec-drift-check` |
| "Auto-fill `AGENTS.md` from this repo's build/test configs" | `bootstrap-agents` | `spec-drift-check` |

## Syncing to Global or Project Skill Directories
Use [`templates/scripts/sync_skills.py`](../templates/scripts/sync_skills.py) (stdlib-only Python 3.9+, never overwrites OpenSpec's own `openspec-*` skills or unrelated custom skills):

```bash
# Sync into user-global ~/.agents/skills (recommended for solo developers):
python3 templates/scripts/sync_skills.py --global

# Sync into a project repository's .agents/skills (recommended for multi-dev teams):
python3 templates/scripts/sync_skills.py --target /path/to/repo/.agents/skills

# Sync directly from a pinned Git tag without cloning this repo:
python3 templates/scripts/sync_skills.py --repo https://github.com/senkivvadym/openspec-sdd-kit.git --ref v1.1.0 --target /path/to/repo/.agents/skills
```

See [`docs/AGENT_SKILLS_GUIDE.md`](../docs/AGENT_SKILLS_GUIDE.md) for authoring standards, progressive disclosure budgets, and the Compound Engineering promotion loop.
