# Nex Earn AI — MVP

A local-first Streamlit dashboard for tracking legitimate microtask opportunities, confirmed earnings, pending approvals, and withdrawals.

## What it does
- Logs task opportunities and expected/actual KSh values.
- Tracks task status: found, in progress, pending approval, completed, paid, rejected.
- Calculates confirmed daily earnings against a KSh 2,000 target.
- Records withdrawals, including M-Pesa references.
- Exports task and payout ledgers to CSV.

## What it does NOT do
- It does not automatically watch ads, generate fake views, submit surveys, bypass CAPTCHAs, or access platform accounts.
- It does not connect to Safaricom or initiate M-Pesa payments.
- It does not guarantee earnings. Verify country eligibility and payout methods on each platform.

## Run on Windows
1. Install Python 3.10 or newer from https://www.python.org/downloads/
2. Extract this ZIP to a folder.
3. Open Command Prompt in that folder.
4. Run:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py
   ```

5. The dashboard opens in your browser, usually at http://localhost:8501.

## Run on macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Cloud deployment
1. Create a GitHub account and a new repository named `nex-earn-ai`.
2. Upload `app.py` and `requirements.txt`.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Create app, select your repository, branch `main`, and entrypoint `app.py`.
5. Deploy.

Important: this MVP uses SQLite on local disk. For cloud use beyond testing, move the database to a persistent managed database (for example, Supabase/Postgres) because cloud app local files may not be durable across rebuilds/restarts. Do not enter M-Pesa PINs, OTPs, passwords, or identity documents into the app.

## Suggested first test
- Add three opportunities manually.
- Mark one as Completed with a real confirmed amount.
- Check the daily progress.
- Add an M-Pesa payout as Requested, then update it to Paid only after the funds arrive.
