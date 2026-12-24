# Week 05 — Failure Hardening, Forced Failures, Cost Benchmark & Secret Audit

## Done
- **Day 22:** Implemented all 6 failure paths from `docs/spec.md` in `src/extract.py` with short user messages (11–14 words, no stack trace, no secrets), rejected garbage PNG-as-`.txt` files, retried only timeouts & `429`, added 8 tests in `tests/test_hardening.py`, and started `HARDENING.md` (`a9accb5`).
- **Day 23:** Added `retry_after` support, exponential backoff + random jitter (max 3 tries), and safe structured logging to `run.log` (`event` + `input_id`, zero keys/PII), verified with `Select-String notice-d23-demo run.log` (`d4d0e2a`).
- **Day 24:** Ran live 10-input cost benchmark (`scripts/bench_d24.py`, paced 4.5s/call for 15 RPM Free Tier) before vs. after `src/prompt_compact.txt`. Input tokens dropped **-35.9%** (`8,290` → `5,310`) and total cost dropped **-16.4%** (`₹0.013815` → `₹0.011543 / input`; `₹11.54 / 1,000`; `₹115.43 / 10,000`) (`2ff45ea`).
- **Day 25:** Audited full Git history (`git log --all --stat -- .env data/private/` and secret pattern scan) — **0 live keys or private files committed**. Closed `HARDENING.md` with table, log excerpt, cost per run, and secret audit; extended `docs/test-plan.md` with all failure tests.

## Broke
- Initial Day 24 benchmark hit the real Gemini Free Tier rate limit (`429 RESOURCE_EXHAUSTED`, 15 RPM). Fixed by adding `4.5s` pacing between calls in `scripts/bench_d24.py`.

## Blocked
- *(Manual)* Still need to submit 1 improvement idea via synKup **"Your Ideas Matter"**.

## Help I gave
- *(TODO — add link if you helped a peer, or write `None yet this week`.)*

## Growth
- Cohort posts made: *(TODO)*
- People brought to synKup: *(TODO)*
- Bugs/ideas filed: *(TODO — add link after submitting "Your Ideas Matter")*

## Next
Plan and rehearse the 3-minute demo (`docs/demo.md`), verify clean-copy handover, record the demo, and tag `v1.0` (Days 26–30).

## Campus post
- *(TODO — paste link to your Week 05 post on synKup.)*
