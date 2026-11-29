def filter_jobs(jobs, query="", status="", city=""):
    """Keep jobs that match the search words, city and status."""
    words = query.lower().split()
    city = city.lower().strip()
    results = []

    for job in jobs:
        if status and job["status"] != status:
            continue
        if city and city not in job["location"].lower():
            continue
        skills = " ".join(job.get("skills", []))
        text = f"{job['title']} {job['company']} {job['location']} {skills}".lower()
        if all(word in text for word in words):
            results.append(job)

    return results
