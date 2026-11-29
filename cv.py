import io
import re
import zipfile
from html import unescape

from pypdf import PdfReader

# Skill name -> words that mean this skill. Add more here if you like.
SKILLS = {
    "Python": ["python"],
    "Java": ["java"],
    "C++": ["c++"],
    "C#": ["c#"],
    "PHP": ["php"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "JavaScript": ["javascript"],
    "React": ["react", "reactjs", "react.js"],
    "Node.js": ["node.js", "nodejs"],
    "Flask": ["flask"],
    "Django": ["django"],
    "SQL": ["sql", "mysql", "postgresql", "sqlite"],
    "Git": ["git", "github"],
    "Android": ["android"],
    "Flutter": ["flutter"],
    "Machine Learning": ["machine learning"],
    "Data Analysis": ["data analysis", "data analytics"],
    "Excel": ["excel"],
    "Data Entry": ["data entry"],
    "SEO": ["seo", "search engine optimization"],
    "Digital Marketing": ["digital marketing", "social media marketing"],
    "Content Writing": ["content writing", "content writer"],
    "Graphic Design": ["graphic design", "graphic designer", "photoshop", "illustrator"],
    "UI/UX": ["ui/ux", "figma"],
    "Networking": ["networking", "ccna"],
    "Communication": ["communication"],
}

MAX_DOCX_BYTES = 5 * 1024 * 1024


def read_cv(filename, data):
    """Return the text of a PDF or DOCX file. Raise ValueError if it cannot be read."""
    name = filename.lower()
    if not name.endswith((".pdf", ".docx")):
        raise ValueError("Please upload a PDF or DOCX file.")

    try:
        if name.endswith(".pdf"):
            pages = PdfReader(io.BytesIO(data)).pages[:10]
            text = "\n".join(page.extract_text() or "" for page in pages)
        else:
            text = read_docx(data)
    except Exception as exc:
        raise ValueError("This file could not be read. Try saving your CV again.") from exc

    if not text.strip():
        raise ValueError("No text found. A scanned or photo CV will not work.")
    return text


def read_docx(data):
    with zipfile.ZipFile(io.BytesIO(data)) as docx:
        info = docx.getinfo("word/document.xml")
        if info.file_size > MAX_DOCX_BYTES:
            raise ValueError("Document is too large.")
        xml = docx.read(info).decode("utf-8")
    xml = re.sub(r"</w:p>|<w:tab/>|<w:br/>", " ", xml)
    return unescape(re.sub(r"<[^>]+>", "", xml))


def find_skills(text):
    """Return the set of known skills mentioned in the text."""
    text = " ".join(text.lower().split())
    found = set()
    for skill, words in SKILLS.items():
        for word in words:
            if re.search(rf"(?<![\w]){re.escape(word)}(?![\w+#])", text):
                found.add(skill)
                break
    return found


def match_jobs(cv_skills, jobs):
    """Rank genuine jobs by how many of their skills appear in the CV."""
    matches = []
    for job in jobs:
        if job["status"] != "genuine":
            continue
        needed = find_skills(f"{job['title']} {job['description']}")
        common = needed & cv_skills
        if not common:
            continue
        matches.append({
            **job,
            "match": round(100 * len(common) / len(needed)),
            "matched": sorted(common),
            "missing": sorted(needed - cv_skills),
        })
    return sorted(matches, key=lambda j: (j["match"], len(j["matched"])), reverse=True)
