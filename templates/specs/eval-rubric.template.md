# Verification & Eval Rubric: [Deliverable / Feature Name]

- **Applies To:** [e.g., Quarterly Vendor Briefs / Client Technical Proposal / LLM Pipeline Output]
- **Pass Threshold:** All **Must-Pass** binary gates = PASS, and average scored rating >= 4.0 / 5.0 (no single score < 3).

---

## 1. Deterministic / Automated Gates (Must-Pass)
| ID | Check | How Verified | Result |
| :--- | :--- | :--- | :--- |
| G1 | Required sections / schema fields all present | Checklist / Schema check | [ ] PASS |
| G2 | Within length / word / latency limits | Automated check | [ ] PASS |
| G3 | Zero secrets, PII, or ungrounded/fabricated citations | Regex / Source check | [ ] PASS |

## 2. Rubric Criteria (1-5 Anchored Scale)
| ID | Criterion | 1 (Fail) | 3 (Acceptable) | 5 (Excellent) | Score |
| :--- | :--- | :--- | :--- | :--- | :--- |
| E1 | **Spec Fidelity** | Ignores requirements or violates Non-Goals | Meets core goals with minor gaps | Meets every requirement and respects all Non-Goals | / 5 |
| E2 | **Evidence & Grounding** | Makes unsupported claims or guesses missing data | Mostly sourced; 1 minor gap | 100% grounded in `sources/`; missing data explicitly tagged `[DATA GAP]` | / 5 |
| E3 | **Edge Case Handling** | Breaks or silently skips boundary/conflicting cases | Handles main errors | Cleanly handles all documented edge, empty, and conflicting states | / 5 |
| E4 | **Clarity & Actionability** | Vague, verbose, or ambiguous | Readable with light edits | Concise, unambiguous, immediately usable by target audience | / 5 |

## 3. Golden Reference Cases (`evals/golden/`)
| Case ID | Input Scenario | Expected Key Outcome / Trap to Avoid |
| :--- | :--- | :--- |
| CASE-01 | Standard happy-path input | Matches target format and exact calculations |
| CASE-02 | Missing source / empty state | Emits explicit `[DATA GAP]` rather than fabricating |
| CASE-03 | Conflicting or invalid input | Flags discrepancy clearly; never silently picks one |
