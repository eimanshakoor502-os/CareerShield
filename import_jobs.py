"""Fetch real jobs from job APIs, scam-check them and save them in Supabase."""
import os
import re
import time
from html import unescape
from pathlib import Path

import requests

from db import save_imported_jobs  # also loads the .env file
from detector import check_job

STAMP = Path(__file__).with_name(".last_import")
SIX_HOURS = 6 * 60 * 60  # Remotive allows at most 4 requests a day


def clean(html):
    """Turn HTML into short plain text."""
    text = unescape(re.sub(r"<[^>]+>", " ", html or ""))
    return " ".join(text.split())


def make_job(source, job_id, title, company, location, description, link, image="",
             salary="", posted=""):
    full_text = clean(description)
    title, company = clean(title), clean(company) or "Company not named"
    location = clean(location) or "Not stated"
    link = link if (link or "").startswith(("https://", "http://")) else ""
    scan = check_job(f"{title} {company} {location} {full_text} {link}")
    return {
        "source": source,
        "source_id": f"{source}-{job_id}",
        "title": title,
        "salary": clean(str(salary or "")) or None,
        "posted_at": posted or None,
        "company": company,
        "location": location,
        "description": full_text[:1500] or title,
        "apply_link": link or None,
        "image_url": image if (image or "").startswith("https://") else None,
        "status": "genuine" if scan["level"] == "genuine" else "suspicious",
    }


def fetch_remotive():
    """Remote jobs. No key needed."""
    response = requests.get("https://remotive.com/api/remote-jobs",
                            params={"limit": 50}, timeout=30)
    response.raise_for_status()
    return [
        make_job("Remotive", j["id"], j["title"], j.get("company_name"),
                 j.get("candidate_required_location"), j.get("description"),
                 j.get("url"), j.get("company_logo"),
                 j.get("salary"), j.get("publication_date"))
        for j in response.json()["jobs"]
    ]


def fetch_jooble():
    """Jobs by keyword and country. Needs a free key in .env."""
    key = os.getenv("JOOBLE_API_KEY")
    if not key:
        print("Jooble skipped: JOOBLE_API_KEY is not in .env")
        return []

    host = os.getenv("JOOBLE_HOST", "pk.jooble.org")
    keywords = os.getenv("JOOBLE_KEYWORDS", "developer,internship,data entry,marketing")
    jobs = []
    for word in keywords.split(",")[:10]:
        response = requests.post(
            f"https://{host}/api/{key}",
            json={"keywords": word.strip(),
                  "location": os.getenv("JOOBLE_LOCATION", "Pakistan")},
            timeout=30,
        )
        if not response.ok:
            # Do not print the URL: it contains the key
            print(f"Jooble error {response.status_code} for '{word.strip()}'")
            break
        jobs += [
            make_job("Jooble", j["id"], j.get("title"), j.get("company"),
                     j.get("location"), j.get("snippet"), j.get("link"),
                     salary=j.get("salary"), posted=j.get("updated"))
            for j in response.json().get("jobs", [])
        ]
    return jobs


def run_import():
    total = 0
    for name, fetch in (("Remotive", fetch_remotive), ("Jooble", fetch_jooble)):
        try:
            jobs = list({job["source_id"]: job for job in fetch() if job["title"]}.values())
            if jobs:
                save_imported_jobs(jobs)
                total += len(jobs)
                print(f"{name}: {len(jobs)} jobs checked and sent to Supabase")
        except requests.RequestException as exc:
            # Only the error type, so no key is ever printed
            print(f"{name} failed: {type(exc).__name__}. Check your internet.")
        except Exception as exc:
            print(f"{name} failed: {exc}")
    if total:
        STAMP.touch()
    return total


def auto_import():
    """Run in the background: import whenever the last import is 6 hours old."""
    while True:
        if not STAMP.exists() or time.time() - STAMP.stat().st_mtime >= SIX_HOURS:
            run_import()
        time.sleep(30 * 60)


if __name__ == "__main__":
    if STAMP.exists() and time.time() - STAMP.stat().st_mtime < SIX_HOURS:
        print("Jobs were imported less than 6 hours ago. Try again later.")
    else:
        run_import()
