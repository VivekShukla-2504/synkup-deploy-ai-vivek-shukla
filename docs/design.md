# Design — Campus Placement Notice Extractor (`src/extract.py`)

One-page design written **before** coding Day 11 (`v1` end-to-end extractor).

## 1. Flow

```text
Notice (.txt)
   │
   ▼
[1. Input validation (Rule)]  ── invalid / too long ──► raise ValueError (flag: invalid_input_file / input_too_long)
   │
   ▼
[2. Gemini extraction (Model: gemini-2.5-flash)]
   │  Prompt asks for JSON with all 14 data keys + flags
   ▼
[3. Post-process & check (Rule)]
   │  • Strip Markdown ```json ... ``` fences
   │  • json.loads()
   │  • Guarantee every required key exists (default: null / [])
   │  • Apply deterministic flags: salary_missing, missing_application_deadline,
   │    conditional_fte_offer, unresolved_link_placeholder
   │  • Extract explicit URL via regex fallback if missing
   ▼
Structured dict / JSON output (15 keys total, including flags)
```

## 2. Components and Files

| File | Responsibility |
| :--- | :--- |
| `src/extract.py` | Main module & CLI: input validation, Gemini API call, fence stripping, schema enforcement, flag rules. |
| `tests/test_extract.py` | Unit tests checking every required key exists, fence stripping, and deterministic flag rules. |
| `tests/test_spec.py` | Day 7 contract tests (`xfail` until verified against live/golden behavior). |
| `tests/test_smoke.py` | Basic environment smoke test. |
| `01-inputs/*.txt` | Five real anonymized placement notices used for manual & end-to-end runs. |
| `evals/golden/*.json` | Hand-checked ordinary (`SecPod`) and awkward (`Recruit CRM`) reference outputs. |

## 3. Rule or Model for Each Field

| Field | Handled By | Reason |
| :--- | :--- | :--- |
| `company_name` | Model | Appears in headings, prose, or intros with no fixed label. |
| `job_role` | Model | Notices use dual titles and role transitions (`Intern -> FTE`). |
| `employment_type` | Model | Stated in prose (`"Full-time"`, 9-month training journey). |
| `internship_stipend` | Model | Mixed currencies (`₹`, `INR`, `Rs`), tiers, and target conditions. |
| `internship_duration` | Model | Written as `"6 months"`, `"5-month"`, or `"Degree completion"`. |
| `traineeship_stipend` | Model | Only present in multi-stage notices (`Recruit CRM`). |
| `fte_ctc` | Model | Mixed formats (`₹8 LPA`, `INR 9,00,000 per annum`, `5 to 7 LPA`). |
| `is_conditional_fte` | Model + Rule | Model reads wording (`"may be offered"`); rule ensures boolean/`null`. |
| `bond_amount` | Model | Rare field (`AIHIFusion`: `"1 Year for Rs.2.25 Lacs"`). |
| `location` | Model | Multi-city lists, flexibility clauses, and `Remote`. |
| `eligibility` | Model | Spread across 1–4 sections or absent (`EPAM`). |
| `application_deadline` | Model + Rule | Model finds exact text; rule never fills it from `onboarding_date`. |
| `onboarding_date` | Model | Keeps start dates separate from application deadlines. |
| `application_link` | Model + Rule | Regex fallback captures explicit `https://` URLs; flags bare `LINK`. |
| `flags` | Rule (deterministic) | Computed from final keys (`salary_missing`, `missing_application_deadline`, etc.). |

## 4. Where Output Is Checked

- **Before model call:** Reject empty input or input exceeding `MAX_INPUT_CHARS` (`40,000`).
- **Right after model call:** Strip Markdown code fences (fixing Day 3 `format drift`), then parse with `json.loads()`.
- **Schema gate:** `normalize_output()` guarantees all 15 keys exist with `null` for missing/undecided values and a `list[str]` for `flags`.
- **Automated tests:** `tests/test_extract.py` verifies every required key exists on every run without hitting paid quotas.

## 5. Alternative Rejected

- **Rejected:** A pure regex / rule-only extractor with no LLM.
- **Why rejected:** Across our 5 real notices (`DIFFERENCES.md`), the exact same fields appear with completely different labels, split lines, prose paragraphs, and multi-stage conditions — regex alone would miss too many valid values or silently misread prose. Hybrid (`gemini-2.5-flash` + deterministic Python checks) stays small, readable, and auditable.
