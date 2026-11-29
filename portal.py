from collections import Counter
from datetime import date

from cv import find_skills
from detector import check_job


def days_ago(value):
    """Turn a date like 2026-11-20T10:00:00 into a short label."""
    try:
        days = (date.today() - date.fromisoformat(str(value)[:10])).days
    except ValueError:
        return None
    if days <= 0:
        return "today"
    return "1 day ago" if days == 1 else f"{days} days ago"


def analyse(job):
    """Add the scam check result and the skills to a job."""
    fields = ("title", "company", "location", "description", "apply_link")
    scan = check_job(" ".join(job.get(name) or "" for name in fields))
    # A job is safe only if both the saved status and the live check agree
    safe = job["status"] == "genuine" and scan["level"] == "genuine"
    skills = sorted(find_skills(f"{job['title']} {job['description']}"))
    return {**job, "status": "genuine" if safe else "suspicious",
            "scan": scan, "skills": skills,
            "age": days_ago(job.get("posted_at"))}


def top_cities(jobs, limit=8):
    return Counter(job["location"].strip().title() for job in jobs).most_common(limit)


def top_skills(jobs, limit=10):
    return Counter(s for job in jobs for s in job["skills"]).most_common(limit)
