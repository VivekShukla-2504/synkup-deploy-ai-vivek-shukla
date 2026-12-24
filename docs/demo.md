# Demo Plan — Campus Placement Notice Extractor (3:00)

- **Audience:** Campus Placement Cell Coordinator (non-engineering role — focuses on student deadlines, offer terms, and trust, not code internals).
- **One thing they leave knowing:** This tool turns messy placement notices into a clean table with clear flags when pay, deadlines, or links are missing — and it refuses to guess.
- **The ask:** *"Run it on next week's placement notices and send me one example where it missed a term or flagged something confusing."*

## Beat Sheet (Total: 3:00)

| Time | Beat | What You Show & Say |
| :--- | :--- | :--- |
| `0:00–0:20` | **The problem** | Show a WhatsApp notice (`SecPod`) next to a multi-page PDF (`Recruit CRM`). Explain in plain words: students miss deadlines or misread conditional offers because salary, eligibility, and dates sit in different places. |
| `0:20–1:20` | **A real input and its output** | Run `python -m src.extract 01-inputs/input_01_secpod.txt`. Point to the clean structured fields (`company_name`, `job_role`, `internship_stipend`, `fte_ctc`, `application_deadline`, `application_link`) and note the cost (~`₹0.01/notice` paid-tier ref; `₹0` free tier). |
| `1:20–2:10` | **A case the tool gets wrong (real limitation)** | Show `data/dirty/dirty_06_hinglish.txt` (from `FOUND.md`). The Hinglish note says *"final stipend interview ke baad confirm hoga"*, yet the model returned `"₹25,000 per month"` with no caveat flag. Also mention `internship_stipend` scored `6/8` on strict exact-match evals. |
| `2:10–2:35` | **What the tool will not do** | State the boundary clearly: it reports extracted eligibility cutoffs (degrees, batch, CGPA) — **it never decides who is eligible to apply**, never guesses a missing deadline or salary, and never submits applications. That decision stays with the Placement Cell coordinator and recruiter. |
| `2:35–3:00` | **The ask & close** | Ask them to try it on next week's real notices and flag one confusing result. Mention the README setup and stop cleanly by `3:00`. |

## Rehearsal Notes

- **Planned time:** `3:00`
- **Actual timed rehearsal:** *(TODO — record your real stopwatch time here when you rehearse out loud before recording Day 29!)*
- **What to cut to stay under 3:00 (2 concrete cuts):**
  1. **Cut the full 15-field walkthrough** during `0:20–1:20` — highlight only the 5 fields a coordinator cares about (`role`, `stipend/CTC`, `location`, `deadline`, `flags`).
  2. **Cut code/Pydantic/CI details** — do not open `src/extract.py`, `tests/`, or GitHub Actions during the 3-minute demo; keep the focus on inputs, outputs, flags, and limits.

## Recording Checklist (Day 29)
- Screen + voice only — **keep `.env`, API keys, `data/private/`, phone numbers, and marks out of the recording.**
- Target length: `≤ 3:00` (hard limit: `3:15`).
- **Day 14 first working demo video:** https://drive.google.com/file/d/1uddEE537xtkWOkYhqmD5oMGvGSSls90J/view?usp=drivesdk
- **Day 29 final demo video link:** *(TODO — paste signed-out-tested link on Day 29.)*

## Known Limitation (From Our Own Evals — Day 27)

- **Eval metric:** `internship_stipend` **fails 2 of 8** exact-match cases (`6/8` in `evals/score.py`, `outputs/d18_preds.json`); `fte_ctc` fails **1 of 8** (`7/8`).
- **Input (`c2_aihifusion_normal`):** `01-inputs/input_04_aihifusion.txt` — `"Stipend: 25,823/- per Month (CTC)"`
- **Wrong / mismatched output:** `"25,823/- per Month"` *(dropped the `(CTC)` qualifier; similarly on `c3_unlox_normal`, it returned `"₹18,000 per month + Up to ₹12,000 performance-based incentives"` instead of `"₹18,000 per month"`).*
- **Why it happens:** Free-text stipend fields have no strict normalization or separate `stipend_notes` / `incentives` column, so the model inconsistently includes or trims parenthetical terms.
- **What a fix takes:** Split compensation into structured numeric + qualifier fields (`stipend_amount_inr`, `incentives_text`, `salary_basis`) and score numeric values separately from qualifier text.
- **How the tool stays safe today:** It never invents a missing salary (`salary_missing` flag enforced by code), preserves raw text instead of rounding/guessing numbers, and recommends human review of any multi-stage or incentive-linked stipend before publishing to students.
- **Owner's reaction:** *(TODO — show this limitation to your Placement Cell coordinator / stand-in and record their reaction here.)*
