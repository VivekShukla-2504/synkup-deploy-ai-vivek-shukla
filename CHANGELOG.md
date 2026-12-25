# Changelog

All notable milestones for **Campus Placement Notice Extractor** (`Extract` track).

## [v1.1] — 2026-12-25

### Added
- **NoticeIQ Web UI (`server.py` + `web/index.html`):** Custom Starlette + Uvicorn backend and responsive Light/Dark HTML/CSS/JS frontend deployed live on Render (`https://synkup-deploy-ai-vivek-shukla.onrender.com`).
- **PDF, Word (.docx) & Batch Multi-File Upload:** `.txt`, `.docx` (stdlib `zipfile` + XML parser including Word tables, with 20 MB uncompressed guard), and text-based `.pdf` drag-and-drop (`pypdf`), live KPI cards, search/filter pills, click-to-sort columns, client-side SHA-256 duplicate skip, and 1-click Excel-ready CSV export.
- **Ground-Truth & Parsing Upgrades (`src/extract.py`):** `temperature=0.0`, `stipend_unconfirmed` Hinglish/English caveat flag, `enrich_numeric_fields()` (`stipend_monthly_inr`, `fte_ctc_min_lpa`, `fte_ctc_max_lpa`, `cgpa_min`), `find_source_evidence()` inline `L<N>:` quotes, and `write_csv()` CLI `--csv` export.
- **Hardening & Polish (`700da23`, `aaa63dd`, `186ac47`, `a1b1166`, `9e59a5f`):** Fixed Dark Mode table/toast/shimmer colors & native `color-scheme`, added 10 MB upload guard, CSV error/null-flags safety, `/health` endpoint, inline SVG favicon, `Ctrl + Enter` shortcut, `rel="noopener noreferrer"`, clipboard/toast/overflow/accessibility fixes, and full mobile/tablet responsiveness.
- **Tests:** Expanded from `25 passed, 3 xfailed` (`v1.0`) to **`33 passed, 3 xfailed`** (`tests/test_docx.py` added; all passing locally & in GitHub Actions CI).

## [v1.0] — 2026-12-24

### Added
- **Days 1–2 (`2b1f024`, `22c996d`, `cfc3cfb`, `de16972`):** Public repo setup, `.gitignore` protecting `.env` and `data/private/`, 5 real anonymized placement notices in `01-inputs/`, `docs/findings.md` (`Observed`, `Assumed`, `Questions`, 3-input 6-row table), and updated `SYNKUP.md`.
- **Day 3 (`0808c60`):** Baseline `scripts/extract_v0.py`, raw outputs (`outputs/extract_v0_raw.json`), token/cost log (`outputs/extract_v0_usage.csv`), and 5 labelled errors in `docs/d03_notes.md`.
- **Days 4–5 (`9e67ca0`, `f4e0458`, `9a3493f`):** 5-row side-by-side comparison in `DIFFERENCES.md`, 3 prioritized open questions, provisional owner decisions, and `weekly/week-01.md`.
- **Days 6–10 (`de08e64`, `ab20ed2`, `325acb5`, `85da2dd`, `84e6e9a`):** `docs/spec.md` (102-word opening, testable contracts, boundaries, 6-row failure table, model plan), 2 golden examples in `evals/golden/`, 3 `xfail` tests in `tests/test_spec.py`, `docs/test-plan.md`, `docs/decisions.md`, and `weekly/week-02.md`.
- **Days 11–15 (`dbece9a`, `30a6746`, `a92669c`, `1cfccfd`, `24e6ee5`, `c791c05`):** 1-page `docs/design.md`, `src/extract.py` hybrid extractor (`gemini-3.5-flash-lite` + deterministic Python rules), 6 dirty variants in `data/dirty/`, `src/prompt.txt` with Pydantic `model_validate_json` & retry-once/`shape_invalid`, `parse_cgpa` (4 asserts preserving 2 decimals), 2-run `perf_counter` cost block, 5-run stability table, property test, and SHA-256 hash-based batch deduplication (`process_batch`).
- **Day 16 (`f656110`):** GitHub Actions CI (`.github/workflows/ci.yml` — **CI #1 GREEN**), updated `README.md`, and `weekly/week-03.md`.
- **Days 17–21 (`3db76c3`, `1e223d6`, `99dd264`, `49fc6d3`, `2b36ec8`):** `FOUND.md` with real confident mistakes, `CONDITIONAL_FTE_RE` grounding fix (`RED → GREEN`), 8-case eval suite (`evals/cases.jsonl`, `evals/score.py`, `tests/test_evals.py`), rejected hardcoded `origin/patch-check` PR replaced by general `fix_corrupted_rupee()`, exact-file regression test, and `weekly/week-04.md`.
- **Days 22–25 (`a9accb5`, `d4d0e2a`, `2ff45ea`, `dfede3c`):** All 6 failure paths with short user messages (≤ 20 words, no stack trace, no secrets), `retry_after` + backoff + jitter (max 3 tries), safe structured `run.log`, live 10-input cost benchmark (`src/prompt_compact.txt` cut input tokens **-35.9%** and total cost **-16.4%** to **`₹0.011543 / input`**), Git history secret audit (**0 live keys**), closed `HARDENING.md`, and `weekly/week-05.md`.
- **Days 26–30 (`71329d2`, `62aa94c`, `156231a`, `v1.0`):** 3-minute `docs/demo.md`, handover-standard `docs/decisions.md`, verified clean-clone `README.md` with `## Handover` and exact error messages, `CHANGELOG.md`, and `weekly/week-06.md`.
