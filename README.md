# Campus Placement Notice Extractor

Day 1 setup repository for the **Campus Placement Notice Extractor** SynKup AI project (**Extract** track).

## Project Structure

```text
synkup-deploy-ai-vivek-shukla/
├── data/
│   └── private/        # Local private files (ignored by Git)
├── tests/
│   └── test_smoke.py   # Basic smoke test
├── .env                # Local secrets (ignored by Git)
├── .env.example        # Template for environment variables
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
   Open `.env` and replace `your_gemini_api_key_here` with your real Gemini API key from [Google AI Studio](https://aistudio.google.com/). Never commit `.env`.

5. **Run tests**
   ```powershell
   pytest
   ```
   Expected output: `1 passed`.
