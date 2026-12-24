# Session Handoff & Progress: [Change Name]

- **Change Folder:** `openspec/changes/<change-name>/`
- **Branch:** `feat/<change-name>`
- **Last Updated:** YYYY-MM-DD HH:MM
- **Current Stage:** Explore | Propose | Apply | Review | Ready to Archive

> Temporary bridge file (<80 lines) for multi-session Tier L work, laptop switching, or autonomous runs. Remove when archiving `openspec/changes/<change-name>/`.

---

## 1. Completed Tasks & Ground Truth
- [x] **T1:** [Summary] *(Commit: `abc1234` — Harness: PASS)*
- [ ] **T2 (NEXT):** [Exact task title from `tasks.md`]
- [ ] **T3:** [Upcoming task]
- **STOP Boundary:** [e.g., Stop after T2 and ask human before touching wire protocol / external contract in T3]

## 2. Tactical Discoveries & Gotchas (Do Not Re-Learn!)
<!-- Capture subtle codebase/hardware/source quirks or dead ends avoided in the previous session. -->
- [e.g., Peripheral DMA requires 4-byte aligned TX buffer; misaligned buffer triggers HardFault.]
- [e.g., Tried approach X, reverted because of circular dependency with module Y.]

## 3. Exact Startup Instructions for Next Session
1. Run `git status` and `git log -n 3 --oneline` to verify repository state.
2. Read `AGENTS.md` and run `openspec instructions apply --change <change-name> --json`.
3. Open only these files to start **T2**:
   - `path/to/file1`
   - `path/to/file2`
4. Run `[verification command]` after completing **T2**, then update this file.
