# Shared Compound Skills (`agentskills.io`)

All skills in this directory follow the **[Agent Skills open standard (`agentskills.io`)](https://agentskills.io)** and are validated mechanically by `python3 scripts/verify_kit.py`.

| Skill | Purpose | Triggered By |
|---|---|---|
| [`code-review/`](code-review/SKILL.md) | Fresh, read-only 3-dimension code review (`git diff` vs. delta specs, Non-Goals, anti-reward-hacking tests, and `AGENTS.md`), with progressive-disclosure [`references/stack-checklists.md`](code-review/references/stack-checklists.md) for Embedded C/C++, Qt C++, and Rust | OpenSpec `change.archive.before` (`sdd-core` / `sdd-strict`) or manual request |
| [`non-sw-review/`](non-sw-review/SKILL.md) | Fresh, read-only deliverable audit checking 100% source grounding against `sources/`, `[DATA GAP]` honesty, confidentiality, Non-Goals, and `evals/` rubrics | OpenSpec `change.archive.before` (`sdd-non-sw`) or manual request |
| [`spec-drift-check/`](spec-drift-check/SKILL.md) | Read-only 4-bucket drift audit comparing living `openspec/specs/` and active changes against current code, tests/deliverables, and recent `git log` | Pre-proposal (`explore`) on existing capabilities, post-merge, or pre-release |
| [`session-handoff/`](session-handoff/SKILL.md) | Persists concise `<80`-line `openspec/changes/<change>/PROGRESS.md` with ground-truth git state, tactical gotchas, and next-session startup instructions | Multi-session Tier L work, laptop switching, or autonomous pause/resume |
| [`bootstrap-agents/`](bootstrap-agents/SKILL.md) | Inspects real repo configs (`CMakePresets.json`, `Cargo.toml`, CI, `sources/`) to auto-tailor `AGENTS.md` with verified commands and legacy landmines | Immediately after running `scripts/init_project.py` |

## Syncing to Global or Project Skill Directories
Use [`templates/scripts/sync_skills.py`](../templates/scripts/sync_skills.py) (stdlib-only Python 3.9+, never overwrites OpenSpec's own `openspec-*` skills or unrelated custom skills):

```bash
# Sync into user-global ~/.agents/skills (recommended for solo developers):
python3 templates/scripts/sync_skills.py --global

# Sync into a project repository's .agents/skills (recommended for multi-dev teams):
python3 templates/scripts/sync_skills.py --target /path/to/repo/.agents/skills

# Sync directly from a pinned Git tag without cloning this repo:
python3 templates/scripts/sync_skills.py --repo https://github.com/senkivvadym/openspec-sdd-kit.git --ref v1.1.0 --target /path/to/repo/.agents/skills

# Mixed teams using Claude Code too (mirrors into .claude/skills alongside .agents/skills):
python3 templates/scripts/sync_skills.py --target /path/to/repo/.agents/skills --also-claude
```

See [`docs/AGENT_SKILLS_GUIDE.md`](../docs/AGENT_SKILLS_GUIDE.md) for authoring standards, progressive disclosure budgets, and the Compound Engineering promotion loop.
