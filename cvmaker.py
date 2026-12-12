import re

CV_FIELDS = ("name", "title", "email", "phone", "city", "summary", "skills",
             "education", "projects", "experience", "certifications")


def split_items(text, limit=30, size=40):
    """Split text separated by commas or new lines into a clean list."""
    items, seen = [], set()
    for part in re.split(r"[,\n;]", text or ""):
        part = " ".join(part.split())[:size]
        if part and part.lower() not in seen:
            seen.add(part.lower())
            items.append(part)
    return items[:limit]


def split_lines(text, limit=12, size=200):
    """One item for every line."""
    lines = [" ".join(line.split())[:size] for line in (text or "").splitlines()]
    return [line for line in lines if line][:limit]


def make_summary(title, skills):
    """A short summary built only from what the user entered."""
    top = skills[:4]
    if not top:
        return ""
    names = top[0] if len(top) == 1 else ", ".join(top[:-1]) + " and " + top[-1]
    who = title or "Motivated candidate"
    return f"{who} skilled in {names}. Eager to learn and contribute in a professional team."


def build_cv(form):
    """Clean the form data. Raises ValueError if the name or skills are missing."""
    skills = split_items(form.get("skills"))
    name = " ".join((form.get("name") or "").split())[:80]
    if not name or not skills:
        raise ValueError("Please enter your name and at least one skill.")

    title = " ".join((form.get("title") or "").split())[:80]
    summary = " ".join((form.get("summary") or "").split())[:500]
    return {
        "name": name,
        "title": title,
        "email": " ".join((form.get("email") or "").split())[:80],
        "phone": " ".join((form.get("phone") or "").split())[:30],
        "city": " ".join((form.get("city") or "").split())[:60],
        "summary": summary or make_summary(title, skills),
        "skills": skills,
        "education": split_lines(form.get("education")),
        "projects": split_lines(form.get("projects")),
        "experience": split_lines(form.get("experience")),
        "certifications": split_lines(form.get("certifications")),
    }