# CareerShield

CareerShield is a job portal that helps users find jobs and spot warning signs of job and internship scams. It is built with Python Flask and Supabase.

## Features

- **Job search** by title, skill, company, city and safety status
- **Scam check** with a risk score and reasons for every job
- **Message checker** for job offers received by message or email
- **CV matching** for PDF and DOCX files, with matched and missing skills
- **Job details** with salary, posting date, source and apply link (when available)
- **Automatic job import** from Remotive and Jooble
- **Admin login** to protect the Post a Job page

## Tools Used

- Python and Flask
- Supabase (PostgreSQL)
- HTML and CSS
- pypdf
- Remotive API and Jooble API

## Setup

1. Create a Supabase project.
2. In the Supabase SQL Editor, run `schema.sql`, then `update2.sql`, then `update3.sql`.
3. Copy `.env.example` to `.env` and fill in these values:

   | Variable | Purpose |
   |---|---|
   | `SUPABASE_URL` | Supabase project URL |
   | `SUPABASE_KEY` | Publishable key |
   | `SUPABASE_SECRET_KEY` | Secret key (keep it private) |
   | `ADMIN_PASSWORD` | Password for the Post a Job page |
   | `JOOBLE_API_KEY` | Optional, for Jooble jobs |

4. On Windows, run this in the VS Code terminal:

   ```powershell
   .\run.bat
   ```

5. Open http://127.0.0.1:5000

## How It Works

- **Scam check:** each warning sign adds points, for example asking for a fee or an OTP (see `detector.py`).
- **CV matching:** known skills found in the CV are compared with the skills in each job (see `cv.py`).
- **Job import:** while the app runs, new jobs are fetched about every 6 hours and saved in Supabase.

## Limitations

- The scam check and CV matching use keyword rules, not an AI model.
- A job with no warning signs is not guaranteed to be genuine.
- Scanned or image-based CVs cannot be read.
- The app is made for local use. It needs more security work before going online.

## Developed By

**Eiman Shakoor**