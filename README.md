# CareerShield

A Flask web app that matches jobs to your CV and checks job messages for scam signs.

## Setup
1. Run `schema.sql`, `update2.sql`, then `update3.sql` in the Supabase SQL Editor.
2. Copy `.env.example` to `.env` and fill in your values. Never share `.env`.
3. In the VS Code terminal run `.\run.bat`
4. Open http://127.0.0.1:5000

## How it works
- CV matching: finds known skills in a PDF/DOCX CV and compares them with each job.
- Scam check: rule-based points for common warning signs (see `detector.py`).

## Limits
- Matching and scam checks use keyword rules, not an AI model.
- The Add Job page has no login. Add one before putting the app online.

## Automatic jobs
While the app runs, it imports jobs every 6 hours from Remotive (remote jobs, no key)
and Jooble (needs `JOOBLE_API_KEY`). Imported jobs show their source and link back to it.
