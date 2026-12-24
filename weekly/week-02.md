# Week 02 — Spec, Boundaries, Failure Table & Model Plan

## Done
- **Day 6:** Wrote `docs/spec.md` opening (102 words, clear `"It will not"` boundary, 5 `OPEN` items) and saved 2 worked golden examples (`evals/golden/ordinary_secpod.json`, `evals/golden/awkward_recruit_crm.json`) (`de08e64`).
- **Day 7:** Rewrote 3 broad spec phrases into exact input → expected output contracts, added 3 `@pytest.mark.xfail` tests in `tests/test_spec.py` (including mandatory `Extract` rule `salary_missing`), and started `docs/test-plan.md` (`ab20ed2`).
- **Day 8:** Added `## Boundaries` (`IN SCOPE`, `OUT OF SCOPE` with reasons + revisit conditions, `PROVISIONAL`), moved direct PDF/OCR upload out of scope, named the decision the tool will not make (deciding student eligibility), and added 1 `"Tempted by, not built"` line (`325acb5`).
- **Day 9:** Added `## Failure behaviour` table (6 triggers, 6 unique flags, `reject` / `partial with a flag` / `retry`) and `## Model plan` using real Day 3 token/cost averages (`~651` in, `~127` out, `~₹0.043/notice` ref cost, `₹2.00/batch` cap) (`85da2dd`).
- **Day 10:** Created `docs/decisions.md` with `## Spec review` (logged `no reply` for owner & senior pending outreach) and resolved the `null` vs. `"not_provided"` inconsistency in `docs/spec.md`.

## Broke
- Spotted a real inconsistency between Day 6 golden JSONs (using `"not_provided"`) and Day 7 `tests/test_spec.py` (asserting `is None` + flag). Fixed in `docs/spec.md`; golden files will be aligned on Day 11.

## Blocked
- Peer spec review (member on another track) and external `"Would this help?"` replies (owner + alumnus/senior) are still pending; recorded honestly as pending/`no reply` in `docs/decisions.md`.

## Help I gave
- *(TODO — add a link to a cohort peer or post you helped, or write `None yet this week`.)*

## Growth
- Cohort posts made: *(TODO — update count after posting Week 02)*
- People brought to synKup: *(TODO)*
- Bugs filed: *(TODO — or `None`)*

## Next
Write the one-page `docs/design.md` and build the first working `src/extract.py` end to end (Day 11).

## Campus post
- *(TODO — paste the link to this week's synKup post here.)*
