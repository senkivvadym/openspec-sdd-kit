# Non-Software Knowledge-Work Guide (OpenSpec `sdd-non-sw`)

Spec-Driven Development works just as powerfully for **non-software deliverables** — executive briefs, consulting proposals, architecture reviews, RFPs, research reports, vendor evaluations, and policy SOPs — by replacing compiler/unit-test harnesses with **source grounding, `[DATA GAP]` honesty, and structured rubric audits**.

---

## 1. Workspace Layout

Initialize any knowledge-work folder with one command:

```bash
python3 scripts/init_project.py \
  --target /path/to/q1-ops-brief \
  --stack non-sw \
  --preset-source https://github.com/<org>/openspec-sdd-kit.git \
  --skills global
```

*(When `--stack non-sw` is passed without `--preset`, `init_project.py` automatically selects `sdd-non-sw` and scaffolds the workspace below.)*

```text
<knowledge-workspace>/
├── AGENTS.md                        # Audience, output formats, red lines, Workflow Overrides
├── openspec/
│   ├── config.yaml                  # Linked to sdd-non-sw preset
│   ├── specs/                       # Living standards, style guides, evergreen policies
│   └── changes/<brief-slug>/        # Active deliverable spec, outline/design, tasks, optional PROGRESS.md
├── sources/                         # READ-ONLY evidence (PDFs, CSVs, transcripts, invoices, notes)
├── deliverables/                    # Final generated outputs (Markdown, Typst/Pandoc PDFs)
└── evals/
    ├── eval-rubric.template.md      # Deterministic Must-Pass gates + 1-5 anchored rubric
    └── golden/                      # Optional good/bad reference examples & trap cases
```

---

## 2. Core Non-SW Red Lines

1. **100% Source Grounding:** Every numeric figure, date, and factual claim in `deliverables/` must cite a concrete file in `sources/` (e.g., `[invoice-2026.pdf, p.2]`). Never extrapolate or fabricate statistics.
2. **Explicit `[DATA GAP]` Honesty:** When an input is missing from `sources/`, emit `[DATA GAP: <what is missing> — owner: <team>]` instead of guessing or silently assuming zero.
3. **Read-Only Evidence:** Never modify files inside `sources/`.
4. **Surface Conflicts, Don't Smooth Over Them:** If two source documents disagree (e.g., Finance invoice vs. Procurement tracker), report both numbers and flag the discrepancy.
5. **Confidentiality & Scope Discipline:** Strip raw PII, secrets, and account numbers; respect exact word/length limits, audience tone, and explicit **Non-Goals**.

---

## 3. Day-to-Day Deliverable Workflow

1. **Drop inputs in `sources/`** (PDFs, spreadsheets, transcripts, raw notes).
2. **Explore & Propose (`openspec new change <slug>`):**
   - `proposal.md`: Audience, decision to support, output format, and explicit **Non-Goals**.
   - `specs/<deliverable>/spec.md`: Concrete `WHEN`/`THEN` requirements covering required sections, length/tone limits, citation format, and `[DATA GAP]` handling.
   - `design.md`: Section outline + source-to-section map.
   - `tasks.md`: Extract facts → draft into `deliverables/` → run `rubric-check`.
3. **Clarify Gate (`spec-check`):** Resolve every `## Open Questions` entry before drafting prose.
4. **Apply:** Draft into `deliverables/` strictly from `sources/`.
5. **Rubric & Fresh Read-Only Audit (`rubric-check` → `non-sw-review`):**
   - Run the `non-sw-review` skill in a fresh read-only context against `openspec/changes/<slug>/`, `sources/`, `evals/`, and `AGENTS.md`.
   - Fix all Critical/High grounding, Non-Goal, or confidentiality findings.
6. **Archive & Compound:** Archive the change, fold any evergreen style/policy rules into `openspec/specs/`, and add recurring editorial lessons to `AGENTS.md` or `evals/`.
