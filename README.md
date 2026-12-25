# Campus Placement Notice Extractor

Hybrid AI extractor (`v1.1`) for the **Campus Placement Notice Extractor** SynKup project (**Extract** track). Turns messy campus placement notices (`.txt`, `.docx`, and text-based `.pdf`) into structured JSON & Excel-ready CSV with explicit missing-value flags — using `gemini-3.5-flash-lite`, Pydantic schema validation, and deterministic Python grounding rules.

- **Live Web App (NoticeIQ v1.1):** https://synkup-deploy-ai-vivek-shukla.onrender.com

## Project Structure

```text
synkup-deploy-ai-vivek-shukla/
├── .github/workflows/ci.yml  # GitHub Actions CI (runs pytest -v on every push)
├── 01-inputs/                # 5 anonymized real placement notices
├── data/
│   ├── dirty/                # 6 broken variants for edge/failure testing
│   └── private/              # Local unedited originals (ignored by Git)
├── docs/                     # spec, design, findings, decisions, test-plan, demo
├── evals/                    # cases.jsonl, score.py, golden/ worked examples
├── exercises/other.py        # Day 19 peer code trace
├── outputs/                  # Saved raw outputs, timing & cost benchmark logs
├── scripts/                  # extract_v0.py (Day 3), bench_d24.py (Day 24)
├── src/                      # extract.py, prompt.txt, prompt_compact.txt
├── tests/                    # test_smoke, test_spec, test_extract, test_evals, test_hardening, test_docx
├── web/                      # index.html (responsive Light/Dark UI)
├── weekly/                   # week-01.md through week-06.md
├── CHANGELOG.md
├── DIFFERENCES.md
├── FOUND.md
├── HARDENING.md
├── run.log
├── pytest.ini
├── server.py                 # Starlette/Uvicorn web server & API (.pdf/.txt, batch)
├── .env                      # Local secrets (ignored by Git)
├── .env.example              # Key name only (no value)
├── .gitignore
├── requirements.txt
├── SYNKUP.md
└── README.md
```

## Windows Setup Instructions (PowerShell)

1. **Clone the repository**
   ```powershell
   git clone https://github.com/VivekShukla-2504/synkup-deploy-ai-vivek-shukla.git
   cd synkup-deploy-ai-vivek-shukla
   ```

2. **Create and activate a virtual environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   > If PowerShell blocks script execution, run:
   > `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

3. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```powershell
   Copy-Item .env.example .env
   ```
   Open `.env` and add your real Gemini API key from [Google AI Studio](https://aistudio.google.com/) after `GEMINI_API_KEY=`. Never commit `.env`.

5. **Run tests**
   ```powershell
   pytest -v
   ```
   Expected output: `33 passed, 3 xfailed` (no API key required for tests).

6. **Run the Web UI (Recommended — Light/Dark theme, PDF, Word & Batch upload)**
   ```powershell
   python server.py
   ```
   Open **http://127.0.0.1:8000** in your browser.

7. **Or run the CLI on a notice**
   ```powershell
   python -m src.extract 01-inputs/input_01_secpod.txt
   ```
   Expected output: JSON with all 15 schema keys (`company_name`, `job_role`, `employment_type`, `internship_stipend`, `internship_duration`, `traineeship_stipend`, `fte_ctc`, `is_conditional_fte`, `bond_amount`, `location`, `eligibility`, `application_deadline`, `onboarding_date`, `application_link`, `flags`) — requires `GEMINI_API_KEY` in `.env`. Add `--csv out.csv` to export Excel-ready CSV.

8. **Score eval set**
   ```powershell
   python evals/score.py
   ```
   Expected output:
   ```text
   n = 8
   company_name: 8/8
   fte_ctc: 7/8
   internship_stipend: 6/8
   location: 8/8
   application_deadline: 8/8
   is_conditional_fte: 8/8
   ```

## Common Errors (Verified)

- **Missing package (`google-genai` not installed):**
  ```text
  ModuleNotFoundError: No module named 'google'
  ```
  *Fix:* Activate `venv` and run `pip install -r requirements.txt`.

- **Missing or placeholder API key in `.env`:**
  ```text
  RuntimeError: GEMINI_API_KEY is missing or still set to placeholder in .env
  ```
  *Fix:* Copy `.env.example` to `.env`, add your real Gemini API key after `GEMINI_API_KEY=`, and save.

- **Invalid or binary input file (e.g., an image renamed to `.txt`):**
  ```text
  [invalid_input_file] Invalid input file. Please provide a non-empty UTF-8 .txt placement notice.
  ```
  *Fix:* Pass a non-empty UTF-8 `.txt` notice.

## Handover

- **Who runs the tool:** Campus Placement Cell Coordinator (or assigned T&P representative) before sharing weekly notices with students.
- **How often:** Weekly / whenever a new placement notice arrives (5–15 notices per week typical).
- **What it needs:** Python 3.12+, `venv` with `requirements.txt` installed, a valid `GEMINI_API_KEY` in `.env` (free tier works at 15 RPM), and UTF-8 `.txt`, `.docx`, or text-based `.pdf` placement notices.
- **How to stop it:** Press `Ctrl + C` in PowerShell to cancel a running CLI extraction. To disable API access permanently, remove `.env` or revoke the key in Google AI Studio.
- **Who to ask:** Vivek Shukla (`https://www.synkup.ai/u/vivek-shukla` / GitHub: `VivekShukla-2504/synkup-deploy-ai-vivek-shukla`).
- **Owner handover run:** *(TODO — log or book the date/time of the Placement Cell coordinator's first live run here, and invite them to synKup as handover contact.)*

## Usability Test Log (Day 16 — 15-Minute Silent Walkthrough)

> Status: Pending live 15-minute session with an external user/cohort member. Record at least 4 timestamps below when they run the tool from this README alone.

| Timestamp | Where they stopped / asked | Fix applied |
| :--- | :--- | :--- |
| `00:00` | *(pending live session)* | — |
| `00:00` | *(pending live session)* | — |
| `00:00` | *(pending live session)* | — |
| `00:00` | *(pending live session)* | — |
