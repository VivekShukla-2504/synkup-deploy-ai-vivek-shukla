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
