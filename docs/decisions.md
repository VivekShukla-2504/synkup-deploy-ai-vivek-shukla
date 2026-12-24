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

## Handover Standard — Top 3 Revisit Conditions, Reversals & Open Question Owners (Day 27)

### Top 3 Decisions & "Revisit If"
1. **D-01 — Structured multi-stage compensation fields** (instead of one flat `salary` string)
   - *Revisit if:* Downstream consumers need a single sortable numeric column (then add parsed `fte_ctc_min_inr` / `fte_ctc_max_inr` alongside verbatim text).
2. **D-02 — JSON `null` + explicit flag for absent fields** (instead of `"not_provided"` string)
   - *Revisit if:* The Placement Cell imports directly into Google Sheets/Excel and prefers a human-readable `"Not provided"` string at export time.
3. **D-04 — Plain-text `.txt` inputs for v1.0** (PDF/OCR pipeline moved out of scope)
   - *Revisit if:* The owner processes 20+ scanned PDF notices per week and approves adding a PDF/OCR ingestion step.

### Reversals Log
- **Day 10:** Reversed `"not_provided"` strings inside JSON data fields (from Day 6 `evals/golden/` drafts) to **JSON `null` + explicit flag** so `tests/test_spec.py` and programmatic checks stay unambiguous.
- **Day 11:** Reversed default model from **`gemini-2.5-flash`** to **`gemini-3.5-flash-lite`** after the live API returned `404 NOT_FOUND` for new users.
- **Day 20:** Rejected candidate hardcoded patch (`origin/patch-check`, `99dd264`: `if output["fte_ctc"] == "•8 LPA"`) and replaced it with general `fix_corrupted_rupee()` across all 4 money fields (`49fc6d3`).

### Open Questions & Owners
| Open Question | Owner |
| :--- | :--- |
| Should we split `stipend_amount_inr` and `incentives_text` to raise `internship_stipend` from `6/8` to `8/8`? | Vivek Shukla (developer) + Placement Cell Coordinator |
| Should `onboarding_date` appear in the final student-facing table? | Placement Cell Coordinator |
| Should `evals/golden/*.json` be migrated from `"not_provided"` to `null`? | Vivek Shukla (developer) |
| Do we need Hindi/Devanagari notice support in v1.1? | Placement Cell Coordinator |

## Read-back

- **Cohort member name:** *(TODO — ask a cohort member to read this file and restate 3 of your choices above in their own words, with their name.)*
- **Choice 1 (in their words):** *(pending)*
- **Choice 2 (in their words):** *(pending)*
- **Choice 3 (in their words):** *(pending)*
