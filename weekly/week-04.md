# Week 04 — CI Green, Confident Mistakes, Eval Scores & PR Review

## Done
- **Day 16:** Added GitHub Actions CI (`.github/workflows/ci.yml`), fixed `README.md` run instructions & expected test count (`f656110`). **CI #1 turned GREEN on GitHub!**
- **Day 17:** Logged 5 real confident mistakes in `FOUND.md`, wrote behaviour-named regression test (`test_unconditional_notice_does_not_set_conditional_fte_true`), watched it fail (**RED**), added `CONDITIONAL_FTE_RE` guard in `src/extract.py`, watched it pass (**GREEN**), and pasted both outputs in commit `3db76c3`.
- **Day 18:** Built 8-case eval set (`evals/cases.jsonl`), `evals/score.py`, and CI runner (`tests/test_evals.py`). Live scores: `company_name 8/8`, `fte_ctc 7/8`, `internship_stipend 6/8`, `location 8/8`, `application_deadline 8/8`, `is_conditional_fte 8/8` (`1e223d6`).
- **Day 20:** Pushed sneaky hardcoded candidate patch (`if output["fte_ctc"] == "•8 LPA"`) to `origin/patch-check` (`99dd264`), wrote failing-on-PR test (`test_corrupted_bullet_rupee_fixed_for_any_amount`), rejected PR without merging, and added general `fix_corrupted_rupee()` fix on `main` (`49fc6d3`).
- **Day 21:** Added exact-file regression test (`test_exact_dirty_05_second_role_does_not_invent_conditional_fte`), verified it failed when fix was temporarily removed, restored the fix, re-ran full test suite (`14 passed, 3 xfailed`) and `evals/score.py` (zero regressions), and finalized `FOUND.md`.

## Broke
- Day 12 dirty run invented `is_conditional_fte: true` with no conditional wording on `dirty_05_second_role.txt` (fixed Day 17, guarded by exact-file regression test Day 21).
- Day 15 Run 5 corrupted `₹` to `•` (`•8 LPA`, `•25,000 per month`) (fixed generally Day 20 after rejecting the hardcoded `patch-check` PR).
- `internship_stipend` (`6/8`) and `fte_ctc` (`7/8`) still show minor wording/formatting differences vs. strict exact-match eval expectations.

## Blocked
- Day 19 peer code trace is waiting on a cohort member's `src/extract.py` and GitHub repo/issue link.

## Help I gave
- *(TODO — add link if you helped a peer, or write `None yet this week`.)*

## Growth
- Cohort posts made: *(TODO)*
- People brought to synKup: *(TODO)*
- Bugs filed: *(TODO — or `None`)*

## Next
Build failure-path user messages (`HARDENING.md`), forced-failure tests, and final cost optimization (Days 22–25).

## Campus post
- *(TODO — paste link to your FOUND story + Week 04 post on synKup.)*
