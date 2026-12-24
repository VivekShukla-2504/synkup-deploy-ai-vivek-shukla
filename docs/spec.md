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

## Boundaries

**Decision the tool will NOT make:** The tool reports extracted eligibility criteria (degrees, batches, branches, CGPA/percentage cutoffs). **It does not decide who is eligible to apply.** That decision belongs to the **Placement Cell coordinator** and the **hiring company's recruiter**.

### IN SCOPE
- Extract core fields (`company_name`, `job_role`, `employment_type`, `internship_stipend`, `internship_duration`, `traineeship_stipend`, `fte_ctc`, `is_conditional_fte`, `bond_amount`, `location`, `eligibility`, `application_deadline`, `onboarding_date`, `application_link`) from plain-text (`.txt`) placement notices into JSON / table format.
- Flag missing or unusual terms (e.g., `salary_missing`, `missing_application_deadline`, `conditional_fte_offer`, `multi_stage_compensation`, `unresolved_link_placeholder`).
- Report raw eligibility cutoffs (such as minimum CGPA or `70%` throughout) without evaluating any student's marks against them.
- Track token usage and estimated cost in `₹` per API call.

### OUT OF SCOPE
- **Deciding student eligibility** — *Reason:* Eligibility rules depend on university/recruiter exceptions and private student records. *Revisit if:* The Placement Cell provides verified rules and explicitly approves an eligibility-checking workflow.
- **Direct PDF/OCR upload pipeline *(moved from IN SCOPE — not needed for a 3-minute demo)*** — *Reason:* Anonymized `.txt` files already prove extraction quality and error handling without adding fragile OCR/PDF dependencies to the demo. *Revisit if:* The owner needs batch drag-and-drop processing of scanned PDF notices after v1.0.
- **Automatic application submission or calendar reminders** — *Reason:* Submitting forms or emailing students creates real-world risk if an extracted deadline or link is wrong. *Revisit if:* Extraction accuracy and human review sign-off are proven over a full placement cycle.

### PROVISIONAL
- **JSON status for absent fields (`null` vs. `"not_provided"`):** Currently using `null` in `tests/test_spec.py` (Day 7) and `"not_provided"` in `evals/golden/` (Day 6); will align to one convention before Day 11 implementation.
- **Splitting `job_role` into `entry_role` and `post_training_role`:** Currently kept as one string; may split if downstream sorting requires separate columns.
- **Separating `required_skills` from `eligibility` (EPAM-style JDs):** Provisional decision is to keep formal degree/batch/CGPA in `eligibility` and technical skills in `required_skills` once reviewed.

**Tempted by, not built:** A WhatsApp bot that automatically forwards extracted notices to students and pings them 24 hours before each deadline (skipped so we focus on accurate, audited extraction first).
