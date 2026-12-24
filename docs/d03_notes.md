# Day 3 — First Model Call Notes (`extract_v0.py`)

## Pre-Run Prediction (Written BEFORE Running the Model)

Inputs to run:
1. `01-inputs/input_01_secpod.txt`
2. `01-inputs/input_02_epam.txt`
3. `01-inputs/input_03_recruit_crm.txt`

Mistakes I expect from the v0 prompt:
1. **Format drift:** The model may wrap the JSON in Markdown fences (```` ```json ... ``` ````) instead of returning pure JSON.
2. **Invention / Overconfidence on `application_deadline` (Input 3 — Recruit CRM):** Recruit CRM mentions `"The batch will be onboarded 5th October 2026."` with no deadline. The model might mistakenly extract the onboarding date as `application_deadline`.
3. **Invention / Overconfidence on `eligibility` (Input 2 — EPAM):** EPAM has no formal eligibility section, only `"capable engineering graduates"` and a skills list. The model might treat technical skills as degree eligibility instead of returning `null`.
4. **Inconsistent `salary` format:** Each notice mixes stipend and FTE CTC differently (`₹25,000 per month` + `₹8 LPA`, `INR 27,500/month` + `INR 8.48 LPA`, and 3-tier `7,500` / `20,000` / `9,00,000`), so the model may drop one tier (omission) or return different structures across the 3 files (format drift).

## Token & Cost Log (`gemini-2.5-flash`)

Source: `outputs/extract_v0_usage.csv` (rates: `$0.30 / 1M` input tokens, `$2.50 / 1M` output tokens, `USD/INR = 84.0`).

| Input File | Tokens In | Tokens Out | Est. Cost (₹) |
| :--- | ---: | ---: | ---: |
| `01-inputs/input_01_secpod.txt` | 260 | 127 | ₹0.033222 |
| `01-inputs/input_02_epam.txt` | 783 | 139 | ₹0.048922 |
| `01-inputs/input_03_recruit_crm.txt` | 911 | 116 | ₹0.047317 |
| **Total (3 calls)** | **1,954** | **382** | **₹0.129461** |

## Error Labels (Verified From `outputs/extract_v0_raw.json`)

1. **`format drift` — `raw_response` (all 3 inputs)**
   - **What happened:** The prompt asked to `"return ONLY valid JSON"`, but Gemini wrapped all 3 replies in Markdown code fences (```` ```json ... ``` ````), which breaks `json.loads()` without extra parsing.
   - **Source line:** Prompt instruction (`scripts/extract_v0.py`): `"return ONLY valid JSON with these exact keys"`

2. **`omission` — `input_03_recruit_crm.txt` (`salary`)**
   - **Model output:** `"INR 9,00,000 per annum"`
   - **Why it is wrong:** It dropped both paid pre-FTE phases (internship and traineeship stipends) and dropped the conditionality (`"may be offered"`).
   - **Source lines:**
     - `"Duration: 3 months | 21 hours/week | Stipend: INR 7,500/month"`
     - `"Duration: 6 months | Full-time (8.5 hours/day) | Stipend: INR 20,000/month"`
     - `"Upon successful completion of the 9-month training journey and based on your performance, you may be offered a full-time role as an Associate Software Engineer with a CTC of INR 9,00,000 per annum."`

3. **`overconfidence` — `input_02_epam.txt` (`eligibility`)**
   - **Model output:** `"Solid fundamentals in at least one programming language (Java, Python, JavaScript/TypeScript, or C#) and a basic understanding of OOP and data structures; basic familiarity with Git and command-line tools; engineering graduates"`
   - **Why it is wrong:** `input_02_epam.txt` has **no** formal eligibility field (no degree list, branch, batch year, or CGPA cutoff). Instead of returning `null` or flagging missing criteria, the model confidently stitched together bullets from `WHAT WE'RE LOOKING FOR` and a passing phrase from `ABOUT THE PROGRAM` (while silently skipping other bullets like curiosity about AI agents and written communication).
   - **Source lines:**
     - `"designed to take capable engineering graduates and turn them into AI-Native Junior Engineers"`
     - `"Solid fundamentals in at least one programming language (Java, Python, JavaScript/TypeScript, or C#) and a basic understanding of OOP and data structures"`

4. **`omission` — `input_02_epam.txt` (`location`)**
   - **Model output:** `"Hyderabad, Coimbatore, and Chennai"`
   - **Why it is wrong:** It omitted the mandatory flexibility/relocation condition right next to the city list.
   - **Source line:** `"Onboarding Location: Hyderabad, Coimbatore, and Chennai (Candidates must be flexible to any EPAM office location)"`

5. **`format drift` — `salary` (across all 3 inputs)**
   - **Model outputs:**
     - Input 1: `"₹8 LPA (Stipend: ₹25,000 per month during 6 months internship)"`
     - Input 2: `"Internship — INR 27,500/month | Full-Time — INR 8.48 LPA"`
     - Input 3: `"INR 9,00,000 per annum"`
   - **Why it is wrong:** Same field came back in 3 incompatible string formats (different currency symbols, separators, ordering, and missing stipend tiers).

## Pre-Run Prediction Check
- Predicted `format drift` (Markdown fences): **Confirmed** (3/3 calls).
- Predicted `overconfidence` on EPAM `eligibility`: **Confirmed**.
- Predicted `omission` / inconsistent `salary` format: **Confirmed**.
- Predicted `application_deadline` mistakenly pulling Recruit CRM's onboarding date (`5th October 2026`): **Did NOT happen** — model correctly returned `null`!

## Cohort Feed Post Draft (Ready to Post on synKup)

> **Day 3 find on my Campus Placement Notice Extractor (`Extract` track):**
> Ran my first v0 script (`gemini-2.5-flash`) on 3 real anonymized placement notices (total cost: ₹0.13 for 3 calls!).
>
> My favorite **confidently-wrong** output: in a Recruit CRM notice, the model extracted `salary: "INR 9,00,000 per annum"` — completely dropping the 3-month internship stipend (`INR 7,500/month`), the 6-month traineeship stipend (`INR 20,000/month`), AND the fact that the ₹9 LPA offer is conditional (`"may be offered... based on your performance"`). A student reading only the extracted table would assume a guaranteed ₹9 LPA offer!
>
> Also caught Markdown fence `format drift` on all 3 replies (` ```json ... ``` `) and `overconfidence` on EPAM's missing formal eligibility section.
>
> Anyone else seeing models flatten multi-stage stipends into a single headline CTC?
