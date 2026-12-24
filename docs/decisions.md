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

## Rule vs. Model per Field (Day 14)

- `company_name` — **small model** (`gemini-3.5-flash-lite`): Appears in headings, intros, or greetings with no fixed label.
- `job_role` — **small model**: Notices use dual titles and role transitions (`Intern -> FTE`) across inconsistent layouts.
- `employment_type` — **small model**: Written inside prose (`"Full-time"`, multi-stage training journey).
- `internship_stipend` — **small model**: Mixed currency formats (`₹`, `INR`, `Rs`), conditions, and durations.
- `internship_duration` — **small model**: Expressed as `"6 months"`, `"5-month"`, or `"Degree completion"`.
- `traineeship_stipend` — **small model**: Only present in multi-stage notices (`Recruit CRM`).
- `fte_ctc` — **small model**: Mixed formats (`₹8 LPA`, `INR 9,00,000 per annum`, `5 to 7 LPA`) and conditional phrasing.
- `is_conditional_fte` — **small model + rule**: Model reads wording (`"may be offered"`); rule enforces `bool | None`.
- `bond_amount` — **small model**: Rare service agreement field (`AIHIFusion`: `"1 Year for Rs.2.25 Lacs"`).
- `location` — **small model**: Multi-city lists, flexibility clauses, and `Remote`.
- `eligibility` — **small model**: Spread across 1–4 sections or absent (`EPAM`).
- `cgpa` — **rule** (`parse_cgpa` in `src/extract.py`): Fixed numeric pattern; preserves 2 decimals so `8.25` never truncates to `8.2`.
- `application_deadline` — **small model + rule**: Model extracts exact text; rule prevents `onboarding_date` from duplicating into `application_deadline`.
- `onboarding_date` — **small model**: Kept separate from application deadlines.
- `application_link` — **small model + rule**: Regex URL fallback captures explicit `https://` links; rule flags bare `LINK` placeholders.
- `flags` — **rule**: Deterministic Python checks (`salary_missing`, `missing_application_deadline`, `conditional_fte_offer`, `multi_stage_compensation`, `unresolved_link_placeholder`, `shape_invalid`).
