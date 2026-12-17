import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()


CACHE_FILE = Path(__file__).with_name("jobs_cache.json")
STATE = {"offline": False, "retry_at": 0.0}

# Shown only if the app was never online on this computer
DEMO_JOBS = [
    {"id": 1, "title": "Python Developer Intern", "company": "Sample Soft (demo)",
     "location": "Lahore", "description": "Skills: Python, Flask, SQL, Git.",
     "status": "genuine", "salary": "Rs 40,000 per month", "apply_link": "https://example.com/apply"},
    {"id": 2, "title": "Frontend Developer", "company": "Demo Web Studio",
     "location": "Multan", "description": "Skills: HTML, CSS, JavaScript, React.",
     "status": "genuine", "apply_link": "https://example.com/apply"},
    {"id": 3, "title": "Data Entry Intern", "company": "Demo Online Work",
     "location": "Remote", "description": "Pay a registration fee first. No interview, earn daily.",
     "status": "suspicious"},
]


def get_jobs():
    """Read jobs from Supabase. With no internet, use the saved copy."""
    if time.time() >= STATE["retry_at"]:
        try:
            jobs = fetch_jobs()
            STATE["offline"] = False
            try:
                CACHE_FILE.write_text(json.dumps(jobs), encoding="utf-8")
            except OSError:
                pass  # read-only hosting (for example Vercel): the cache is optional
            return jobs
        except (requests.RequestException, RuntimeError) as exc:
            STATE["offline"] = True
            STATE["retry_at"] = time.time() + 60  # do not wait for the network on every page
            print(f"Offline mode: {type(exc).__name__}. Showing saved jobs.")

    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return DEMO_JOBS
            jobs = fetch_jobs()
            STATE["offline"] = False
                        try:
                CACHE_FILE.write_text(json.dumps(jobs), encoding="utf-8")
            except OSError:
                pass  # read-only hosting (for example Vercel): the cache is optional
            return jobs
            return jobs
        except (requests.RequestException, RuntimeError) as exc:
            STATE["offline"] = True
            STATE["retry_at"] = time.time() + 60  # do not wait for the network on every page
            print(f"Offline mode: {type(exc).__name__}. Showing saved jobs.")

    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return DEMO_JOBS


def fetch_jobs():
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL or SUPABASE_KEY is missing in the .env file.")

    response = requests.get(
        f"{url.rstrip('/')}/rest/v1/jobs",
        headers={"apikey": key},
        params={"select": "*", "order": "id"},
        timeout=5,
    )
    if not response.ok:
        raise RuntimeError(f"Supabase error {response.status_code}: {response.text}")
    return response.json()


def add_job(job):
    """Save a new job. Uses the secret key, which stays on the server."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SECRET_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL or SUPABASE_SECRET_KEY is missing in the .env file.")

    try:
        response = requests.post(
            f"{url.rstrip('/')}/rest/v1/jobs",
            headers={"apikey": key, "Prefer": "return=minimal"},
            json=job,
            timeout=10,
        )
    except requests.RequestException:
        raise RuntimeError("No internet. A job cannot be saved offline.")
    STATE["retry_at"] = 0  # show the new job right away
    if not response.ok:
        raise RuntimeError(f"Supabase error {response.status_code}: {response.text}")


def save_imported_jobs(jobs):
    """Save many jobs at once. Jobs that are already saved are updated."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SECRET_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL or SUPABASE_SECRET_KEY is missing in the .env file.")

    response = requests.post(
        f"{url.rstrip('/')}/rest/v1/jobs",
        headers={"apikey": key,
                 "Prefer": "resolution=merge-duplicates,return=minimal"},
        params={"on_conflict": "source_id"},
        json=jobs,
        timeout=30,
    )
    if not response.ok:
        raise RuntimeError(f"Supabase error {response.status_code}: {response.text}")