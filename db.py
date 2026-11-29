import os

import requests
from dotenv import load_dotenv

load_dotenv()


def get_jobs():
    """Read all jobs from the Supabase 'jobs' table."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL or SUPABASE_KEY is missing in the .env file.")

    response = requests.get(
        f"{url.rstrip('/')}/rest/v1/jobs",
        headers={"apikey": key},
        params={"select": "*", "order": "id"},
        timeout=10,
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

    response = requests.post(
        f"{url.rstrip('/')}/rest/v1/jobs",
        headers={"apikey": key, "Prefer": "return=minimal"},
        json=job,
        timeout=10,
    )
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
