# Legacy Baseline Spec: [Domain / Module / Process Name]

- **Status:** Draft (Reverse-Engineered) | Verified Baseline
- **Scope / Code Paths / Source Docs:** `src/<area>/`, `tests/<area>/` *(or `sources/<area>/`)*
- **Extracted On:** YYYY-MM-DD
- **Verified By:** [Human Owner]

> **Purpose:** Captures *observed current behavior* of an untouched brownfield/legacy area before modifying it ("Strangler-Fig Archaeology"). Once verified by a human, archive it as a baseline OpenSpec change into `openspec/specs/<capability>/spec.md`, then propose behavioral modifications as clean deltas on top.

---

## 1. Current Scope & Responsibilities
<!-- 2-3 sentences describing what this legacy area actually owns today (not what we wish it owned). -->

## 2. Observed Behavior (Backed by Evidence)
<!-- Every bullet MUST cite the exact file/function/document where this behavior was observed. -->
- **B1 — [Behavior]:** [Exact current behavior] *(Evidence: `path/to/file.cpp:L42-L78`)*
- **B2 — [Behavior]:** [Exact current behavior] *(Evidence: `sources/doc.pdf, p.4`)*

## 3. Load-Bearing Quirks & Hidden Constraints (DO NOT "CLEAN UP")
<!-- Weird legacy behaviors that downstream hardware, protocols, or partners depend on. -->
- **Quirk 1:** [e.g., Frame parser expects 2 trailing padding bytes on v1 firmware] *(Evidence / Ticket)*

## 4. External Dependencies & Blast Radius
- **Upstream callers / inputs:** [Who calls or feeds this area]
- **Downstream consumers / side effects:** [Peripherals, wire protocols, databases, reports affected]

## 5. Suspicious Behavior / Needs Human Confirmation
<!-- Likely bugs, dead paths, or contradictions found during archaeology. Never assume — confirm! -->
- [ ] `[NEEDS HUMAN CONFIRMATION]` [e.g., Timeout is hardcoded to 47 ms in `bus.cpp:L19` — intentional or historical accident?]
- [ ] `[NEEDS HUMAN CONFIRMATION]` [e.g., Doc A says 30 days, Doc B says 14 days — which policy applies?]

## 6. Characterization Safety Net
<!-- Lock down existing behavior before editing. -->
- [ ] Characterization tests / baseline snapshots exist for B1..Bn and pass on untouched code/docs.
- [ ] Human verified Sections 2-5 and resolved blocking `[NEEDS HUMAN CONFIRMATION]` items.
