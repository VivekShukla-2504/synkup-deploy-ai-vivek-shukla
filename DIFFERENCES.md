# Input Differences — 5 Real Placement Notices (`Extract` Track)

Side-by-side comparison of all **5 anonymized inputs** in `01-inputs/` (6 columns, 5 data rows).

**Cell markers:**
- **MISSING** — Field does not appear anywhere in the document.
- **EMPTY** — Field label appears, but the value is blank/`null`.
- **ODD** — Field exists, but has an unusual, conditional, multi-stage, or ambiguous shape.

| Input | Role | Salary / Stipend *(structured: Stipend \| FTE/PPO CTC)* | Location | Eligibility | Deadline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `input_01_secpod.txt` (SecPod) | `Software Engineer – Python/C++ (Fresher)` | **Stipend:** `₹25,000/month` (6 mo) \| **FTE CTC:** `₹8 LPA` *(direct)* | `Bengaluru` | `MCA/MTech` (`2026 and 2027 batches` in intro) | `September 28, 2026, 11:59 AM` |
| `input_02_epam.txt` (EPAM) | **ODD:** Dual title — `AI-Native Software Engineering Intern` / `Intern + Full-Time Employee` | **Stipend:** `INR 27,500/month` (5 mo) \| **FTE CTC:** `INR 8.48 LPA` | **ODD:** Multi-city + flexibility clause — `Hyderabad, Coimbatore, and Chennai` (flexible to any office) | `not_provided` (**MISSING** — only skills bullets, no degree/batch/CGPA) | `not_provided` (**MISSING**) |
| `input_03_recruit_crm.txt` (Recruit CRM) | **ODD:** Role changes after training — `Trainee Software Engineer` → `Associate Software Engineer` | **ODD — Stipend:** `INR 7,500/month` (3 mo), `INR 20,000/month` (6 mo) \| **FTE CTC:** `INR 9,00,000/yr` *(conditional: performance)* | `Remote` | `2027` freshers — `BE / B. Tech / BCA / B.Sc. / MTech / MCA /M.Sc. in Computers` | `not_provided` (**MISSING** — only onboarding date `5th October 2026`) |
| `input_04_aihifusion.txt` (AIHIFusion) | `Associate Software Engineer` | **ODD — Stipend:** `25,823/- per Month (CTC)` \| **FTE CTC:** `Rs 5.00 LPA` \| **Bond:** `1 Year / Rs.2.25 Lacs` | `Delhi / Gurugram` | **ODD:** Split across 4 places — Batch `2027`, degrees (MCA must have BCA), branches, `70%` throughout & Maths, no backlogs | `not_provided` (**MISSING**) |
| `input_05_unlox.txt` (Unlox Academy) | `Business Development Associate (Internship)` | **ODD — Stipend:** `₹15,000`–`₹18,000/month` (+ up to `₹12,000` incentives) \| **PPO CTC:** `5 to 7 LPA` | `HSR Layout, Bengaluru` | `UG/PG students (pursuing or completed)` | `not_provided` (**MISSING**) |

*(None of the 5 inputs contained an `EMPTY` field label with a blank value.)*

---

## Patterns

1. **Multiple shapes in `Salary / Stipend` (5/5 inputs differ):**
   - Currency format changes across inputs: `₹`, `INR`, `Rs`, and no symbol (`25,823/-`).
   - Annual CTC format changes across inputs: `₹8 LPA`, `INR 8.48 LPA`, `INR 9,00,000 per annum`, `Rs 5.00 LPA`, and a range `5 to 7 LPA`.
   - Every single notice combines at least two pay phases (stipend + FTE/PPO CTC), and 3 of 5 attach conditions (performance-based conversion, target-linked stipend, or service bond).
2. **Multiple shapes in `Eligibility` (4 filled, 1 missing):**
   - Input 1 splits batch (`2026 and 2027 batches`) from degree (`MCA/MTech`).
   - Input 3 puts batch and 7 degrees on one line (`BE / B. Tech / BCA / B.Sc. / MTech / MCA /M.Sc. in Computers`).
   - Input 4 splits eligibility across 4 separate fields (`Batch`, `Eligible Degrees`, `Eligible Branches`, `Eligibility`).
   - Input 5 uses broad status text (`UG/PG students (pursuing or completed)`) with no batch or degree names.
3. **Multiple shapes in `Location`:**
   - Single city (`Bengaluru`), neighborhood + city (`HSR Layout, Bengaluru`), slash-separated pair (`Delhi / Gurugram`), multi-city list with relocation clause, and `Remote`.
4. **Application Deadline is absent in company JDs:**
   - Only the Placement Cell message (`input_01_secpod.txt`) contains an application deadline (`1/5`). All 4 company JD/hiring PDFs omit the deadline (`4/5` missing).

## Exceptions

- **Conditional FTE conversion & 3-tier pay:** `01-inputs/input_03_recruit_crm.txt:30-35` — Lists 3 separate compensation stages (`INR 7,500/month`, `INR 20,000/month`, and `INR 9,00,000 per annum`) where FTE is conditional (`"may be offered... based on your performance"`).
- **Onboarding date instead of deadline:** `01-inputs/input_03_recruit_crm.txt:51` — `"The batch will be onboarded 5th October 2026."` can be mistaken for an application deadline.
- **Unresolved link placeholder in source PDF:** `01-inputs/input_03_recruit_crm.txt:40` — Reads `"Where to apply? - LINK"` with no visible URL text.
- **No formal eligibility section (only prose + skills):** `01-inputs/input_02_epam.txt:16` and `01-inputs/input_02_epam.txt:19-25` — Only mentions `"capable engineering graduates"` in prose and lists technical skills under `WHAT WE'RE LOOKING FOR`, with no degree/batch/CGPA criteria.
- **Mandatory relocation/flexibility clause:** `01-inputs/input_02_epam.txt:5` — `"Onboarding Location: Hyderabad, Coimbatore, and Chennai (Candidates must be flexible to any EPAM office location)"` adds a binding condition beyond the city list.
- **Dual job title on consecutive lines:** `01-inputs/input_02_epam.txt:3-4` — Heading says `AI-Native Software Engineering Intern` while line 4 says `Job Title: Intern + Full-Time Employee`.
- **Service agreement / bond attached to compensation:** `01-inputs/input_04_aihifusion.txt:38` — `"Service Agreement: 1 Year for Rs.2.25 Lacs"` affects true job terms but is separate from `CTC`.
- **Prior-degree restriction inside Eligibility:** `01-inputs/input_04_aihifusion.txt:26` — `"MCA (Must have done BCA)"` restricts MCA candidates by their undergraduate degree.
- **10th & 12th Maths-specific cutoff:** `01-inputs/input_04_aihifusion.txt:32` — Requires `"minimum of 70% throughout 10th, 12th, UG, and PG, with at least 70% in Mathematics in both 10th and 12th."`
- **No currency symbol on stipend:** `01-inputs/input_04_aihifusion.txt:36` — `"Stipend: 25,823/- per Month (CTC)"` omits `₹`/`INR`/`Rs` and labels a monthly stipend as `(CTC)`.
- **Target-linked variable stipend floor:** `01-inputs/input_05_unlox.txt:22-23` — Stipend drops from `₹18,000` to `₹15,000` below 50% target achievement, with up to `₹12,000` incentives above 100%.
- **PPO salary given as a range with no currency symbol:** `01-inputs/input_05_unlox.txt:27` — `"5 to 7 LPA"`.
- **Duration can shrink based on performance:** `01-inputs/input_05_unlox.txt:18` — `"6 months (can be reduced to 3 months based on performance)"`.
- **Split-line label/value formatting:** `01-inputs/input_01_secpod.txt:5-6`, `01-inputs/input_01_secpod.txt:15-19`, `01-inputs/input_01_secpod.txt:28-29` — Field labels sit on one line and values on the next line (with leading spaces on lines 22 and 29).

## Needs an owner decision

1. **Compensation schema:** Should `salary` be one free-text field, or split into structured columns (`internship_stipend`, `traineeship_stipend`, `fte_ctc_min`, `fte_ctc_max`, `is_conditional`, `bond_amount`)?
2. **Missing values:** When `application_deadline` or formal `eligibility` is missing (4/5 JDs lack a deadline; EPAM lacks degree/batch criteria), should the output store `null` or a status like `"not_provided"`?
3. **EPAM-style skills vs. eligibility:** Should technical skills under `WHAT WE'RE LOOKING FOR` stay separate from `eligibility` (degree/branch/batch/CGPA)?
4. **Range & currency normalization:** Should `₹8 LPA`, `INR 9,00,000 per annum`, and `5 to 7 LPA` all be normalized to numbers in INR/year (or kept verbatim as text)?
5. **Dual roles:** For `Intern + Full-Time` or `Trainee → Associate Software Engineer`, should the extractor record only the entry role, the post-training role, or both?
6. **Non-deadline dates:** Should dates like `"onboarded 5th October 2026"` be placed in a separate `onboarding_date` field so they never collide with `application_deadline`?
