# Week 03 — First Working Extractor, Dirty Inputs, Validation & CI

## Done
- **Day 11:** Wrote 1-page `docs/design.md` before coding (`dbece9a`), then built `src/extract.py` end to end on `01-inputs/input_01_secpod.txt` with `pytest.ini` and key-existence tests (`30a6746`). Switched model to `gemini-3.5-flash-lite` after `gemini-2.5-flash` returned `404 NOT_FOUND` for new users.
- **Day 12:** Created 6 broken variants in `data/dirty/` and ran `src/extract.py` on each without changing code (`a92669c`); caught false `is_conditional_fte: true` invention on `dirty_05_second_role.txt` and Hinglish omission on `dirty_06_hinglish.txt`.
- **Day 13:** Moved prompt to `src/prompt.txt`, added `response_schema`, Pydantic `model_validate_json`, retry-once + `shape_invalid` flag, 3 broken-output tests, and before/after table (`1cfccfd`). A 1-line prompt fix turned `"application_link": "LINK"` into `null` + `unresolved_link_placeholder`.
- **Day 14:** Added `parse_cgpa` rule (4 asserts passing, `8.25` preserved), field-by-field rule/model decisions in `docs/decisions.md`, and 2-run `perf_counter` timing + cost block in `docs/findings.md` (`~₹0.011/run`, `₹10.95` per 1,000 inputs ref cost; `₹0` actual on free tier) (`24e6ee5`).
- **Day 15:** Ran `input_01_secpod.txt` 5 times and logged stability table in `docs/findings.md`, added property test + hash-based batch deduplication (`process_batch`) with idempotency test (`c791c05`).
- **Day 16:** Added GitHub Actions CI (`.github/workflows/ci.yml`) running `pytest -v` on every push, updated `README.md` with run instructions & accurate expected test output (`10 passed, 3 xfailed`), and added the timestamp log template for the live 15-minute walkthrough.

## Broke
- `gemini-2.5-flash` returned `404 NOT_FOUND` on Day 11 (fixed by switching to `gemini-3.5-flash-lite`).
- On Day 15's 5-run test, Run 5 corrupted the `₹` symbol to `•` (`•8 LPA`), and `eligibility` / `is_conditional_fte` varied between runs.
- `README.md` still had Day 1 instructions (`Expected output: 1 passed` and no `python -m src.extract` command) — fixed during Day 16 review.
- Live 15-minute silent walkthrough with another person is still pending; no fake timestamps logged.

## Blocked
- Waiting to complete the live 15-minute README walkthrough and record 4+ real timestamps (plus DocVault upload on synKup due Day 16).

## Help I gave
- *(TODO — add link if you helped a peer, or write `None yet this week`.)*

## Growth
- Cohort posts made: *(TODO)*
- People brought to synKup: *(TODO)*
- Bugs filed: *(TODO — or `None`)*

## Next
Catch confident model mistakes in `FOUND.md`, write a failing test first, fix it, and measure accuracy with `evals/score.py` (Days 17–18).

## Campus post
- *(TODO — paste link to this week's synKup post here.)*
