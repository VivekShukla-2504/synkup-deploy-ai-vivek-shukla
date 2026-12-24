# Decisions — Campus Placement Notice Extractor

## Spec review (Day 10)

- **Peer reviewer (another track):** *(Pending — share `docs/spec.md` with a `Reconcile` or `Retrieve` cohort member and ask them to write what the tool does and their first 3 tests without asking questions first.)*
- **Peer question count:** `0 recorded so far (pending peer review)`
- **Fixes made during Day 10 spec review:**
  1. Resolved the real inconsistency inside `docs/spec.md` between `"not_provided"` (used in Day 6 `evals/golden/` drafts) and JSON `null` (required by the Day 7 `Extract` track test rule `salary: null` + `"salary_missing"`). Standardized the spec on **`null` + explicit flag** so the builder does not have to guess.
- **External "Would this help?" outreach:**
  - **Project owner (Placement Cell / Coordinator):** `no reply` (external coordinator unavailable so far; acting provisionally as developer/owner per Day 5 notes).
  - **Alumnus / senior in tech:** `no reply` *(pending send — invite link to synKup if they are not on it).*

## Decision Log

| ID | Choice | Option set aside | Why | Open question |
| :--- | :--- | :--- | :--- | :--- |
| D-01 | Split compensation into structured fields (`internship_stipend`, `traineeship_stipend`, `fte_ctc`, `is_conditional_fte`, `bond_amount`) | One flat `salary` string | All 5 real notices combine multiple pay phases, conditions, or bonds; a flat string caused Day 3 `omission` (`input_03_recruit_crm.txt`). | Should we also store parsed numeric INR values alongside verbatim strings? |
| D-02 | Use JSON `null` for absent fields + explicit flag in `flags` (e.g., `salary_missing`, `missing_application_deadline`) | `"not_provided"` string inside data fields | Matches the Day 7 `Extract` track requirement and makes programmatic checks unambiguous. | Align `evals/golden/*.json` strings to `null` before Day 11 tests switch from `xfail`. |
| D-03 | Keep `onboarding_date` separate from `application_deadline` | Put any date into `application_deadline` | Prevents onboarding dates like `"5th October 2026"` (`input_03_recruit_crm.txt:51`) from masquerading as application deadlines. | Confirm with owner whether `onboarding_date` is needed in the final CSV/table view. |
| D-04 | Use `.txt` inputs for v1.0 and move direct PDF/OCR pipeline out of scope | Build PDF/OCR parser before v1.0 | A 3-minute demo only needs accurate extraction and failure flags; OCR adds fragile dependencies too early. | Revisit after v1.0 if owner asks for drag-and-drop PDF upload. |
