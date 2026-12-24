# Campus Placement Notice Extractor — Spec (v0.1)

## Opening

This tool is built for a campus Placement Cell coordinator (and the students reading their notices). Every week, hiring notices arrive as messy WhatsApp messages and multi-page PDFs where role, stipend, CTC, eligibility, and deadlines sit in different places and formats — so students miss deadlines or misread conditional offers as guaranteed packages. This tool extracts those fields into a clean, structured table and flags missing or unusual terms. **It will not** guess, invent, or fill in any deadline, eligibility rule, or guaranteed CTC that is absent from the notice, and it will not decide eligibility or apply on a student's behalf.

## Peer Reply (Another Track)

- **Peer reply link:** *(OPEN — post the Opening paragraph above in the synKup cohort thread, ask a member on another track what they think the tool outputs, and paste the link to their reply here.)*

## Golden Worked Examples (`evals/golden/`)

Each pair is saved once in `evals/golden/` with the hand-checked expected output against its real anonymized source in `01-inputs/`:

1. **Ordinary example — SecPod (`01-inputs/input_01_secpod.txt`)**
   - Expected output: [`evals/golden/ordinary_secpod.json`](../evals/golden/ordinary_secpod.json)
   - Why it is ordinary: All core fields are explicitly stated (`SecPod`, `Software Engineer – Python/C++ (Fresher)`, `₹25,000 per month`, `₹8 LPA`, `Bengaluru`, `MCA/MTech`, `2026 and 2027 batches`, `September 28, 2026, 11:59 AM`).
   - Minor quirk: Labels and values sit on separate lines (split-line WhatsApp format).

2. **Awkward example — Recruit CRM (`01-inputs/input_03_recruit_crm.txt`)**
   - Expected output: [`evals/golden/awkward_recruit_crm.json`](../evals/golden/awkward_recruit_crm.json)
   - Why it is awkward:
     - Three-stage compensation (`INR 7,500/month` for 3 months, `INR 20,000/month` for 6 months, conditional `INR 9,00,000 per annum`).
     - No `application_deadline` — only `"The batch will be onboarded 5th October 2026."` (`01-inputs/input_03_recruit_crm.txt:51`), which must go into `onboarding_date`, **not** `application_deadline`.
     - Unresolved `"Where to apply? - LINK"` (`01-inputs/input_03_recruit_crm.txt:40`) with no visible URL.

## Unsure / Still Open (`OPEN`)

- **OPEN — Status representation:** Should absent fields serialize as `"not_provided"` (as drafted in the golden JSON files above) or JSON `null` with a separate `missing_fields` list?
- **OPEN — Currency & salary normalization:** Should values stay verbatim (`"₹8 LPA"`, `"INR 9,00,000 per annum"`) or also include parsed numeric fields (`fte_ctc_inr_annual: 800000`)?
- **OPEN — Conditional CTC wording:** For notices like `input_03_recruit_crm.txt` (`"may be offered"`), is a boolean `is_conditional_fte: true` enough, or should we quote the exact condition text?
- **OPEN — Dual role titles:** For `Intern + Full-Time` or `Trainee -> Associate Software Engineer`, should `job_role` stay one combined string or split into `entry_role` and `post_training_role`?
- **OPEN — EPAM-style skills vs. eligibility:** When a JD omits formal degree/batch criteria and lists only skills under `WHAT WE'RE LOOKING FOR`, should those skills go in a separate `required_skills` field while `eligibility` stays `null`?

## Testable Requirements (Day 7)

Rewritten from broad phrases into exact input → expected output contracts (no vague adverbs):

1. **Missing salary stays empty and is flagged (`Extract` track rule)**
   - **Replaced phrase:** *"flags missing or unusual terms"*
   - **Input:** A placement notice with no salary, stipend, or CTC text anywhere.
   - **Expected output:** `salary` is `null` and `"salary_missing"` is present in `flags`.
   - **Proves it false:** Returning any guessed number (e.g., `"₹6 LPA"`, `0`) or omitting `"salary_missing"` from `flags`.
   - **Test:** `tests/test_spec.py::test_missing_salary_returns_null_and_flag`

2. **Onboarding date is not treated as `application_deadline`**
   - **Replaced phrase:** *"extracts those fields into a clean, structured table"*
   - **Input:** `01-inputs/input_03_recruit_crm.txt` (contains `"The batch will be onboarded 5th October 2026."`, no application deadline).
   - **Expected output:** `application_deadline` is `null`, `onboarding_date` is `"5th October 2026"`, and `"missing_application_deadline"` is present in `flags`.
   - **Proves it false:** Setting `application_deadline` to `"5th October 2026"`.
   - **Test:** `tests/test_spec.py::test_onboarding_date_not_used_as_deadline`

3. **Conditional multi-stage offer keeps stipends and conditional flag**
   - **Replaced phrase:** *"misread conditional offers as guaranteed packages"*
   - **Input:** `01-inputs/input_03_recruit_crm.txt` (3-month stipend, 6-month stipend, `"may be offered... based on your performance"`).
   - **Expected output:** `internship_stipend` contains `"7,500"`, `traineeship_stipend` contains `"20,000"`, `fte_ctc` contains `"9,00,000"`, `is_conditional_fte` is `true`, and `"conditional_fte_offer"` is in `flags`.
   - **Proves it false:** Returning only `"INR 9,00,000 per annum"` or setting `is_conditional_fte` to `false`.
   - **Test:** `tests/test_spec.py::test_conditional_multistage_offer_preserved`
