# Day 2 Findings — Input Document Analysis

> **Primary Document Read Completely:** `01-inputs/input_02_epam.txt` (EPAM Systems — AI-Native Software Engineering Intern, 2 pages)
> **Status:** 5 of 5 real input documents collected and anonymized in `01-inputs/`.

## Observed

Facts directly visible in `input_02_epam.txt`:
- Company name is explicitly present (`EPAM` / `EPAM India` / `EPAM Systems`).
- Role title is `AI-Native Software Engineering Intern` with `Job Title: Intern + Full-Time Employee`.
- Onboarding locations are listed as `Hyderabad, Coimbatore, and Chennai`, with a note that candidates must be flexible to any EPAM office location.
- The internship training program duration is `5 months`, followed by transition to a full-time role upon successful completion.
- A mandatory self-study learning path must be completed before joining as an intern.
- Compensation is explicitly stated: Internship — `INR 27,500/month`; Full-Time — `INR 8.48 LPA`.
- Required skills and qualities are listed under `WHAT WE'RE LOOKING FOR` (Java, Python, JavaScript/TypeScript, or C#; OOP and data structures; Git and CLI; written communication; first-principles thinking).
- Optional skills are listed under `NICE TO HAVE` (LLM API exposure, basic prompt engineering, GitHub profile).
- No application deadline is mentioned anywhere in the document.
- No formal eligibility criteria (degree, branch, graduation batch/year, or CGPA cutoff) are listed anywhere in the document — only the phrase `"capable engineering graduates"` appears in the program description.
- No application link or contact email/phone number appears in the document.
- Notice footer marks the document as `EPAM Systems | Confidential`.

## Assumed

Interpretations or guesses that **need confirmation** from the data owner:
- Application deadline and registration link are probably shared separately in the placement cell message/email rather than inside the JD PDF.
- Degree and batch eligibility (e.g., B.Tech/M.Tech/MCA, 2026/2027 batch) are likely enforced by the placement cell before sharing the PDF.
- The `INR 8.48 LPA` figure is assumed to be the total CTC (annual), though the PDF does not break down fixed vs. variable pay.
- No conversion guarantee is explicitly stated, but `"Upon successful completion of the internship, you will transition into a full-time role"` suggests conversion is tied to meeting training criteria.

## Questions

Questions for the data owner:
1. When a company JD PDF omits **Application Deadline** and **Eligibility** (degree/batch/CGPA), should the extractor output `null`, or a status like `"not_provided"`?
2. Should **Salary** be extracted as a single string, or split into structured fields (`internship_stipend` and `fte_ctc`)?
3. When multiple inputs exist for the same drive (a placement cell WhatsApp/email notice + an attached JD PDF), should they be combined into one record or extracted independently?
4. For `EPAM Systems | Confidential` documents, is keeping the anonymized text copy in the public Git repository acceptable, or should confidential JDs be stored only in `data/private/`?

## Field Analysis Table

Analyzed across the **3 supplied inputs**:
- **Input 1:** `01-inputs/input_01_secpod.txt` (SecPod — Placement Cell Notice)
- **Input 2:** `01-inputs/input_02_epam.txt` (EPAM Systems — JD PDF)
- **Input 3:** `01-inputs/input_03_recruit_crm.txt` (Recruit CRM — JD PDF)

| Field Name | Data Type | Input 1 | Input 2 | Input 3 |
| :--- | :--- | :--- | :--- | :--- |
| Company Name | string | FILLED (`SecPod`) | FILLED (`EPAM`) | FILLED (`Recruit CRM`) |
| Job Role | string | FILLED (`Software Engineer – Python/C++ (Fresher)`) | FILLED (`AI-Native Software Engineering Intern`) | FILLED (`Trainee Software Engineer`) |
| Salary | string | FILLED (`₹25,000/month; ₹8 LPA`) | FILLED (`INR 27,500/month; INR 8.48 LPA`) | FILLED (`INR 7,500/mo; INR 20,000/mo; INR 9,00,000/yr`) |
| Location | string | FILLED (`Bengaluru`) | FILLED (`Hyderabad, Coimbatore, Chennai`) | FILLED (`Remote`) |
| Eligibility | string | FILLED (`MCA/MTech; 2026 & 2027 batches`) | MISSING (no degree/batch section; only skills listed) | FILLED (`2027 freshers; BE/B.Tech/BCA/B.Sc./MTech/MCA/M.Sc.`) |
| Application Deadline | date/datetime | FILLED (`September 28, 2026, 11:59 AM`) | MISSING (not present in document) | MISSING (only onboarding date `5th October 2026` given) |

### State Legend
- **FILLED:** Field exists in the document and contains a value.
- **EMPTY:** Field label exists in the document, but its value is blank/`null`.
- **MISSING:** Field does not exist anywhere in the document.

*(None of the 3 inputs contained an `EMPTY` field label with a blank value.)*

## Open Questions (Day 5)

Ordered so the item that changes the extractor design **most** comes first:

1. **QUESTION — Compensation schema (single text vs. structured stages):** All 5 real inputs mix monthly stipends, multi-stage training pay, conditional FTE/PPO CTC, incentives, or service bonds (see `DIFFERENCES.md`). Should the output table keep one `salary` string or split into separate fields (`internship_stipend`, `traineeship_stipend`, `fte_ctc_min`, `fte_ctc_max`, `is_conditional`, `bond_amount`)?
   - **Who settles it:** Project owner (Placement Cell / Coordinator) — or a cohort member standing in if the owner is unavailable.
2. **QUESTION — Missing `application_deadline` and formal `eligibility`:** Four of 5 JDs omit an application deadline, and EPAM omits degree/batch/CGPA eligibility entirely. Should absent fields store `null` (empty), or an explicit `"not_provided"` flag?
   - **Who settles it:** Project owner (Placement Cell / Coordinator).
3. **ASSUMING — Non-deadline dates stay separate from `application_deadline`:** Currently assuming dates like `"The batch will be onboarded 5th October 2026"` (`01-inputs/input_03_recruit_crm.txt:51`) belong in a separate `onboarding_date` field (or are ignored) rather than placed in `application_deadline`.
   - **Who settles it:** Project owner (Placement Cell / Coordinator) — confirm whether students want `onboarding_date` tracked in the final table.

> **Decision record (2026-12-24):** No separate Placement Cell coordinator was available to reply today. As the project developer / individual contributor (`Vivek Shukla`, recorded in `SYNKUP.md`), I made the following **provisional** decisions so Day 6 spec work can proceed — open to revise if a Placement Cell coordinator or cohort reviewer gives feedback later:
> - **Q1 (Compensation schema):** Split compensation into structured parts (`Stipend`, `FTE/PPO CTC`, plus conditional/bond notes) instead of one flat string — updated `DIFFERENCES.md` table accordingly.
> - **Q2 (Missing values):** Use explicit `not_provided` status for absent deadlines and formal eligibility (marked `not_provided` in `DIFFERENCES.md` alongside **MISSING**).
> - **Q3 (Non-deadline dates):** Keep `onboarding_date` separate from `application_deadline`.

## Dirty Input Runs (Day 12)

Six broken variants of `01-inputs/input_01_secpod.txt` saved in `data/dirty/` and run through `src/extract.py` (`gemini-3.5-flash-lite`) **with no code fixes applied yet**. Raw outputs saved in `outputs/d12_dirty_runs.json`.

| Input File | Break Applied | What We Got | Label |
| :--- | :--- | :--- | :--- |
| `data/dirty/dirty_01_removed_salary.txt` | Removed `Stipend` and `Direct FTE CTC` lines | `internship_stipend: null`, `traineeship_stipend: null`, `fte_ctc: null`, `flags: ["salary_missing"]` | **PASS** |
| `data/dirty/dirty_02_empty_deadline.txt` | Kept `*Deadline:*` label with blank value | `application_deadline: null`, `flags: ["missing_application_deadline"]`, but `eligibility` dropped `(2026 and 2027 batches)` | **PARTIAL / inconsistency** |
| `data/dirty/dirty_03_unit_change.txt` | Changed `₹25,000 per month` → `Rs 25,000/- p.m.` and `₹8 LPA` → `Rs 8,00,000 p.a.` | Extracted verbatim (`"Rs 25,000/- p.m."`, `"Rs 8,00,000 p.a."`) — accurate, not normalized | **PASS (format drift)** |
| `data/dirty/dirty_04_linebreak_value.txt` | Split `Software Engineer –\nPython/C++` and `Benga\nluru` across lines | Cleanly rejoined role and `Bengaluru`; all other fields intact | **PASS** |
| `data/dirty/dirty_05_second_role.txt` | Added a second role (`QA Automation Engineer – Python`, `₹6 LPA`) | Merged both roles/CTCs into one string **and falsely set `is_conditional_fte: true` + `conditional_fte_offer` flag** despite no conditional wording | **FAIL (invention / overconfidence)** |
| `data/dirty/dirty_06_hinglish.txt` | Added Hinglish line (`final stipend interview ke baad confirm hoga`) | Returned `"₹25,000 per month"` with `flags: []` — dropped the Hinglish condition that the final stipend is unconfirmed | **FAIL (omission)** |

*(No code or prompt changes were made on Day 12. Real mistakes above are saved for Day 13 prompt tuning and Day 17 `FOUND.md`.)*

## Prompt Change Before vs. After (Day 13)

Moved prompt to `src/prompt.txt`, added `response_schema` + Pydantic `model_validate_json`, and added retry-once with `shape_invalid` flag.

**One-line prompt change (`src/prompt.txt:17`):**
- **Before:** `- application_link (string or null)`
- **After:** `- application_link (string or null — must be an actual URL or email; use null if the notice only says "LINK" or has no URL)`

Raw outputs saved in `outputs/d13_before.json` and `outputs/d13_after.json`.

| Input | Field | Earlier Baseline (Day 3 / Day 12) | Prompt v1 (`d13_before.json`) | Prompt v2 (`d13_after.json`) | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dirty_05_second_role.txt` | `is_conditional_fte` | `true` *(invented)* | `null` | `null` | **Fixed** (no invention) |
| `dirty_05_second_role.txt` | `fte_ctc` | `"₹8 LPA / ₹6 LPA"` | `"₹8 LPA"` | `"₹8 LPA"` | Second-role CTC still omitted |
| `input_02_epam.txt` | `eligibility` | Stitched skills bullets *(overconfidence)* | `null` | `null` | **Fixed** (stays `null`) |
| `input_03_recruit_crm.txt` | `application_link` | *(not extracted on Day 3)* | `"LINK"` *(placeholder as value)* | `null` + `unresolved_link_placeholder` flag | **Fixed by 1-line change** |

## Timing, Tokens & Cost Block (Day 14)

Input: `01-inputs/input_01_secpod.txt` (run twice back-to-back on `gemini-3.5-flash-lite`; raw log: `outputs/d14_timing.json`).
Price page reference date: **2026-12-24** (estimated paid-tier reference rates: `$0.10 / 1M` input tokens, `$0.40 / 1M` output tokens, `USD/INR = 84.0`; actual charge on Google AI Studio Free Tier = **₹0**).

| Run | Load (ms) | Model Call (ms) | Validate (ms) | Total (ms) | Tokens In | Tokens Out | Cached Tokens | Est. Cost (₹) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Run 1 | 1.01 | 2,871.53 | 0.09 | 2,872.63 | 601 | 174 | 0 | ₹0.010895 |
| Run 2 | 0.62 | 1,376.11 | 0.18 | 1,376.92 | 601 | 177 | 0 | ₹0.010996 |
| **Average** | **0.82** | **2,123.82** | **0.14** | **2,124.78** | **601** | **175.5** | **0** | **₹0.010945** |

- **Estimated cost per run:** `₹0.010945` *(~1.1 paise)*
- **Estimated cost per 1,000 inputs:** `₹0.010945 × 1,000 = ₹10.95`
- **Observation:** Over **99.9%** of wall-clock latency is the network/model call (`1.38s–2.87s`); loading and Pydantic validation take `< 1.2 ms`.

## Five-Run Stability Table (Day 15)

Ran `01-inputs/input_01_secpod.txt` **5 times** on `gemini-3.5-flash-lite` (raw output: `outputs/d15_five_runs.json`).

| Field | Stable? | Note |
| :--- | :--- | :--- |
| `company_name` | **Stable** | `"SecPod"` in 5/5 runs. |
| `job_role` | **Stable** | `"Software Engineer – Python/C++ (Fresher)"` in 5/5 runs. |
| `employment_type` | **Stable** | `"Full-time"` in 5/5 runs. |
| `internship_stipend` | **Varies** | `"₹25,000 per month"` (runs 1–3), `"25,000 per month"` (run 4), `"•25,000 per month"` (run 5 corrupted `₹`). |
| `internship_duration` | **Stable** | `"6 months"` in 5/5 runs. |
| `traineeship_stipend` | **Stable** | `null` in 5/5 runs. |
| `fte_ctc` | **Varies** | `"₹8 LPA"` (runs 1–3), `"8 LPA"` (run 4), `"•8 LPA"` (run 5 corrupted `₹`). |
| `is_conditional_fte` | **Varies** | `null` in 4 runs, `false` in run 2. |
| `bond_amount` | **Stable** | `null` in 5/5 runs. |
| `location` | **Stable** | `"Bengaluru"` in 5/5 runs. |
| `eligibility` | **Varies** | `"MCA/MTech"` in 4 runs, `"MCA/MTech, 2026 and 2027 batches"` in run 3 (covered by property test). |
| `application_deadline` | **Stable** | `"September 28, 2026, 11:59 AM"` in 5/5 runs. |
| `onboarding_date` | **Stable** | `null` in 5/5 runs. |
| `application_link` | **Stable** | `"https://forms.example.com/placement-registration-01"` in 5/5 runs. |
| `flags` | **Stable** | `[]` in 5/5 runs. |

## 10-Input Cost Benchmark — Before vs. After Lever (Day 24)

- **Model:** `gemini-3.5-flash-lite` (raw usage logs: `outputs/d24_cost_benchmark.json`, script: `scripts/bench_d24.py`, paced 4.5s/call to stay under Free Tier 15 RPM limit).
- **Inputs (n = 10):** All 5 files in `01-inputs/` + first 5 files in `data/dirty/`.
- **Lever pulled:** Replaced verbose `src/prompt.txt` with compact `src/prompt_compact.txt` (removed redundant prose + 400-char example JSON).
- **Pricing reference date:** **2026-12-24** (estimated paid-tier rates: input `$0.10 / 1M` tokens, output `$0.40 / 1M` tokens, `USD/INR = 84.0`; actual Free Tier charge = **₹0**).

### Measured Totals (n = 10) & Arithmetic

- **BEFORE (`src/prompt.txt`):**
  - `tokens_in = 8,290`, `tokens_out = 2,039`, `cached_tokens = 0`
  - Input cost: `(8,290 / 1,000,000) × 0.10 × 84.0 = ₹0.069636`
  - Output cost: `(2,039 / 1,000,000) × 0.40 × 84.0 = ₹0.068510`
  - Total (10 inputs): `₹0.069636 + ₹0.068510 = ₹0.138146` → **`₹0.013815` / input**
- **AFTER (`src/prompt_compact.txt`):**
  - `tokens_in = 5,310` (**-35.9%**), `tokens_out = 2,108`, `cached_tokens = 0`
  - Input cost: `(5,310 / 1,000,000) × 0.10 × 84.0 = ₹0.044604`
  - Output cost: `(2,108 / 1,000,000) × 0.40 × 84.0 = ₹0.070829`
  - Total (10 inputs): `₹0.044604 + ₹0.070829 = ₹0.115433` → **`₹0.011543` / input** (**-16.4% total cost**)

### Monthly Cost Comparison (₹)

| Volume | Before (`src/prompt.txt`) | After (`src/prompt_compact.txt`) | Savings |
| :--- | ---: | ---: | ---: |
| 1 input | ₹0.013815 | ₹0.011543 | ₹0.002272 (-16.4%) |
| 100 inputs / month | ₹1.38 | ₹1.15 | ₹0.23 |
| 1,000 inputs / month | ₹13.81 | ₹11.54 | ₹2.27 |
| 10,000 inputs / month | ₹138.15 | ₹115.43 | ₹22.72 |

## Peer Code Trace (Day 19 — `exercises/other.py`)

- **Peer repo:** https://github.com/monika7scripts/synkup-deploy-ai-monika-negi
- **File copied:** `src/extract.py` → saved as [`exercises/other.py`](../exercises/other.py)
- **Main signature:** `extract_notice(text: str, source_file: str = "input.txt", model_name: str = "gemini-3.5-flash-lite") -> dict[str, Any]`
- **Return value:** A dict dumped from `NoticeExtraction` Pydantic model (`source_file`, `company_name`, `roles`, `location`, `ctc_raw`, `ctc_min_lpa`, `ctc_max_lpa`, `stipend_raw`, `stipend_monthly_inr`, `deadline_date`, `apply_link`, `company_website`, `flags`).
- **Traced input:** `("01-inputs/input_01_secpod.txt", <SecPod notice text>)` via `run_batch()` and `extract_notice()`.

### Line-by-Line Trace (8 Values)

| Line | Variable | Value |
| :--- | :--- | :--- |
| 92 | `seen` | `set()` (initialized empty when `None` is passed) |
| 93 | `results` | `[]` |
| 95 | `source_file` | `"01-inputs/input_01_secpod.txt"` |
| 96 | `h` | 16-char SHA-256 hex digest of `f"{source_file}\n{text}"` |
| 99 | `seen` | `{h}` (added **before** `extract_notice()` executes) |
| 43 | `model_name` | `"gemini-3.5-flash-lite"` (default parameter) |
| 44 | `api_key` | Value of `os.getenv("GEMINI_API_KEY")` (or `None` if `.env` was not loaded in shell) |
| 46 | return (if no key) | `{"source_file": "01-inputs/input_01_secpod.txt", ..., "flags": ["api_key_missing"]}` |

### Three Sentences
1. **What the code does:** It reads placement notices, deduplicates them in-memory by a 16-char SHA-256 hash (`input_hash`), calls `gemini-3.5-flash-lite` at `temperature=0.0` with a Pydantic `NoticeExtraction` response schema, and retries once on `ValidationError` before falling back to `flags=["shape_invalid"]`.
2. **What I would change:** I would call `load_dotenv()` before `os.getenv("GEMINI_API_KEY")` and move `seen.add(h)` to **after** `extract_notice()` succeeds without `api_key_missing` / `shape_invalid`, so failed notices aren't permanently skipped on rerun.
3. **What I do not understand:** In `run_batch()` (line 99), why is `h` added to `seen` before `extract_notice()` runs—is skipping failed notices on retry intentional (to avoid re-billing on broken inputs), or an oversight?

- **GitHub issue link:** *(TODO — open an issue on `https://github.com/monika7scripts/synkup-deploy-ai-monika-negi/issues/new` with sentence #3 above and paste the issue URL here.)*
