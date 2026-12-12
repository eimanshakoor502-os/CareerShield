import hmac
import os
import secrets
import threading
import time

from flask import Flask, abort, redirect, render_template, request, session, url_for

from cv import find_skills, match_jobs, read_cv
from cvmaker import CV_FIELDS, build_cv
from db import STATE, add_job, get_jobs
from detector import check_job
from import_jobs import auto_import
from portal import analyse, top_cities, top_skills
from search import filter_jobs

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB upload limit

FIELDS = ("title", "company", "location", "description")
LINK_FIELDS = ("apply_link", "image_url", "salary")  # optional
@app.context_processor
def offline_flag():
    return {"offline": STATE["offline"]}


def form_token():
    session.setdefault("token", secrets.token_hex(16))
    return session["token"]


def check_token():
    """Blocks other websites from submitting our forms."""
    token = session.get("token")
    if not token or request.form.get("token") != token:
        abort(400, "Form expired. Go back, refresh the page and try again.")


@app.errorhandler(413)
def too_large(_error):
    return render_template("match.html", token=form_token(), skills=None, jobs=[],
                           error="File is too large. The limit is 2 MB."), 413


def load_jobs():
    return [analyse(job) for job in get_jobs()]


@app.route("/")
def home():
    try:
        all_jobs = load_jobs()
    except Exception as exc:
        app.logger.error("Could not load jobs: %s", exc)
        all_jobs = []
    safe = [job for job in all_jobs if job["status"] == "genuine"]
    return render_template("index.html", latest=safe[::-1][:5], cities=top_cities(safe),
                           skills=top_skills(safe), total=len(all_jobs),
                           flagged=len(all_jobs) - len(safe))


@app.route("/check", methods=["GET", "POST"])
def check():
    text = request.form.get("description", "").strip()
    result = check_job(text) if text else None
    return render_template("check.html", text=text, result=result)


@app.route("/jobs")
def jobs():
    query = request.args.get("q", "").strip()
    city = request.args.get("city", "").strip()
    status = request.args.get("status", "")
    try:
        results = filter_jobs(load_jobs(), query, status, city)[::-1]
        error = None
    except Exception as exc:
        app.logger.error("Could not load jobs: %s", exc)
        results, error = [], "Jobs could not be loaded. Check the terminal."
    return render_template("jobs.html", jobs=results, error=error,
                           query=query, city=city, status=status)


@app.route("/jobs/<int:job_id>")
def job_detail(job_id):
    try:
        job = next((j for j in load_jobs() if j["id"] == job_id), None)
    except Exception as exc:
        app.logger.error("Could not load job: %s", exc)
        abort(503, "Job could not be loaded. Check the terminal.")
    if job is None:
        abort(404)
    return render_template("job.html", job=job)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        check_token()
        password = os.getenv("ADMIN_PASSWORD", "")
        entered = request.form.get("password", "")
        if not password:
            error = "ADMIN_PASSWORD is missing in the .env file."
        elif hmac.compare_digest(entered.encode(), password.encode()):
            session.clear()
            session["admin"] = True
            return redirect(url_for("add"))
        else:
            time.sleep(1)  # slows down password guessing
            error = "Wrong password."

    return render_template("login.html", error=error, token=form_token())


@app.route("/logout", methods=["POST"])
def logout():
    check_token()
    session.clear()
    return redirect(url_for("home"))


@app.route("/add", methods=["GET", "POST"])
def add():
    if not session.get("admin"):
        return redirect(url_for("login"))

    form = {name: request.form.get(name, "").strip() for name in FIELDS + LINK_FIELDS}
    error = None

    if request.method == "POST":
        check_token()

        if not all(form[name] for name in FIELDS):
            error = "Please fill in all required fields."
        elif form["apply_link"] and not form["apply_link"].lower().startswith(
                ("https://", "http://", "mailto:")):
            error = "Apply link must start with https://, http:// or mailto:"
        elif form["image_url"] and not form["image_url"].lower().startswith("https://"):
            error = "Image link must start with https://"
        else:
            result = check_job(" ".join(form.values()))
            status = "genuine" if result["level"] == "genuine" else "suspicious"
            try:
                add_job({**form, "status": status})
                return redirect(url_for("jobs"))
            except Exception as exc:
                app.logger.error("Could not save job: %s", exc)
                error = str(exc)

    return render_template("add.html", form=form, error=error, token=form_token())


@app.route("/match", methods=["GET", "POST"])
def match():
    skills, results, error = None, [], None

    if request.method == "POST":
        check_token()
        file = request.files.get("cv")
        if not file or not file.filename:
            error = "Please choose your CV file."
        else:
            try:
                # The CV is read in memory only; it is not saved
                skills = sorted(find_skills(read_cv(file.filename, file.read())))
                if skills:
                    results = match_jobs(set(skills), load_jobs())
            except ValueError as exc:
                error = str(exc)
            except Exception as exc:
                app.logger.error("Could not match jobs: %s", exc)
                skills, error = None, "Jobs could not be loaded. Check the terminal."

    return render_template("match.html", skills=skills, jobs=results,
                           error=error, token=form_token())


@app.route("/cv-builder", methods=["GET", "POST"])
def cv_builder():
    form = {name: request.form.get(name, "").strip() for name in CV_FIELDS}
    cv, results, error = None, [], None

    if request.method == "POST":
        check_token()
        try:
            cv = build_cv(form)
            # Skills typed by the user, plus skills found in projects and experience
            text = " ".join(cv["skills"] + cv["projects"] + cv["experience"])
            results = match_jobs(find_skills(text), load_jobs())[:6]
        except ValueError as exc:
            error = str(exc)
        except Exception as exc:
            app.logger.error("Could not match jobs: %s", exc)

    return render_template("cv_builder.html", form=form, cv=cv, jobs=results,
                           error=error, token=form_token())


if __name__ == "__main__":
    # In debug mode Flask starts twice; import only in the process that serves pages
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        threading.Thread(target=auto_import, daemon=True).start()
    app.run(debug=True)