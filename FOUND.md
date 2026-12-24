# FOUND — Confident Model Mistakes & Regression Fixes

## Inputs Checked Field by Field (6+ inputs, 3+ from `data/dirty/`)

- Clean inputs: `01-inputs/input_01_secpod.txt`, `01-inputs/input_02_epam.txt`, `01-inputs/input_03_recruit_crm.txt`
- Dirty inputs: `data/dirty/dirty_01_removed_salary.txt`, `data/dirty/dirty_02_empty_deadline.txt`, `data/dirty/dirty_05_second_role.txt`, `data/dirty/dirty_06_hinglish.txt`

---

## Mistake #1 (Primary Fix) — Invented `is_conditional_fte: true` with no conditional wording

- **Input:** `data/dirty/dirty_05_second_role.txt` (logged in `outputs/d12_dirty_runs.json`)
- **Model answer:** `"is_conditional_fte": true`, `"flags": ["conditional_fte_offer"]`
- **Source line:** `*Role 1:* Software Engineer – Python/C++ (Fresher)` / `*Role 2:* QA Automation Engineer – Python (CTC: ₹6 LPA)` / `*Direct FTE CTC:* ₹8 LPA` (no `"may be offered"`, `"based on performance"`, or `"PPO"` wording anywhere in the file).
- **Why it looked right:** Multi-stage campus notices like Recruit CRM genuinely include conditional FTE conversion, so seeing two roles and two CTC figures made `conditional_fte_offer` look completely plausible to a human skimming the table.
- **What was true:** The notice never states that FTE conversion is conditional; `is_conditional_fte` should be `null` (and `"conditional_fte_offer"` should **not** be flagged).
- **How we caught it:** During the Day 12 dirty-input run (`data/dirty/dirty_05_second_role.txt`), compared every field line-by-line against the source text and noticed zero conditional keywords.
- **Regression tests:**
  - `tests/test_extract.py::test_unconditional_notice_does_not_set_conditional_fte_true` (unit test)
  - `tests/test_extract.py::test_exact_dirty_05_second_role_does_not_invent_conditional_fte` (exact-file Day 21 regression test; verified **FAIL** when fix was temporarily removed, then **PASS** when restored)
- **Fix:** Added a deterministic grounding check (`CONDITIONAL_FTE_RE`) in `src/extract.py::normalize_output()`. `is_conditional_fte` may only remain `True` if explicit conditional conversion wording appears in the source text; otherwise it is reset to `None`.

---

## Other Real Mistakes Found During Checks

2. **Corrupted currency symbol (`input_01_secpod.txt`, Day 15 Run 5 — `outputs/d15_five_runs.json`)**
   - **Source line:** `₹25,000 per month` and `₹8 LPA`
   - **Model answer:** `"•25,000 per month"` and `"•8 LPA"`
   - **Why it looked right:** Numbers and units matched perfectly; only the leading symbol quietly turned into a bullet `•`.

3. **Skills list stitched into formal `eligibility` (`input_02_epam.txt`, Day 3 — `outputs/extract_v0_raw.json`)**
   - **Source line:** `WHAT WE'RE LOOKING FOR` bullets (no degree/batch/CGPA section exists)
   - **Model answer:** Long string combining programming skills + `"engineering graduates"`
   - **Why it looked right:** Every phrase actually appeared in the PDF, just in the wrong section.

4. **Placeholder word `"LINK"` returned as `application_link` (`input_03_recruit_crm.txt`, Day 13 v1 — `outputs/d13_before.json`)**
   - **Source line:** `Where to apply? - LINK`
   - **Model answer:** `"application_link": "LINK"`
   - **Why it looked right:** It copied the exact text after the dash, preventing `unresolved_link_placeholder` from firing. *(Fixed on Day 13 by 1-line prompt update in `src/prompt.txt:17`.)*

5. **Dropped Hinglish condition on stipend (`data/dirty/dirty_06_hinglish.txt`, Day 12 — `outputs/d12_dirty_runs.json`)**
   - **Source line:** `Note: Is role ke liye apply karna zaroori hai, aur final stipend interview ke baad confirm hoga.`
   - **Model answer:** `"internship_stipend": "₹25,000 per month"`, `"flags": []`
   - **Why it looked right:** Matched the English `*Stipend:*` line cleanly while silently ignoring the Hinglish caveat below it.

---

## Day 20 PR Review — Candidate Minimal Patch (`patch-check` branch, `99dd264`)

- **Symptom:** On Day 15 Run 5 (`outputs/d15_five_runs.json`), the model returned `"•25,000 per month"` and `"•8 LPA"` instead of `"₹25,000 per month"` and `"₹8 LPA"`.
- **Candidate patch reviewed (`origin/patch-check`):**
  ```python
  if output["fte_ctc"] == "•8 LPA":
      output["fte_ctc"] = "₹8 LPA"
  ```
- **Trick caught:** **Special case for our single sample.** It neither checks `internship_stipend`, `traineeship_stipend`, or `bond_amount`, nor handles any other amount (like `"•12 LPA"`).
- **Why the patch looked right:** It was 2 lines long, had zero side effects, and made the single failing SecPod `"•8 LPA"` assertion turn green.
- **Real cause:** Model output encoding glitch replacing `₹` (`\u20b9`) with bullet `•` (`\u2022`) before numeric currency values.
- **Test that `patch-check` fails for the real reason:** `tests/test_extract.py::test_corrupted_bullet_rupee_fixed_for_any_amount` (asserts `"•25,000 per month"` → `"₹25,000 per month"` and `"•12 LPA"` → `"₹12 LPA"`).
- **PR decision:** **CLOSE `patch-check` PR without merging.** Replaced on `main` with `fix_corrupted_rupee()` (uses `BULLET_RUPEE_RE` across all 4 money fields whenever `₹` exists in `source_text`).
