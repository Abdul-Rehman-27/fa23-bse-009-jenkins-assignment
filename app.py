import json
import os
import re
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory


app = Flask(__name__)
DATA_FILE = os.environ.get("DATA_FILE", "submissions.json")
URL_PATTERN = re.compile(r"^https?://[^\s/$.?#][^\s]*$", re.IGNORECASE)
REQUIRED_FIELDS = ["student_name", "registration_number", "assignment_title", "submission_url"]


def load_submissions():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_submission(entry):
    data = load_submissions()
    data.append(entry)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def validate_submission(form):
    """Return a list of error messages. Empty list means the submission is valid."""
    errors = []
    for field in REQUIRED_FIELDS:
        if not form.get(field, "").strip():
            errors.append(f"{field} is required")
    url = form.get("submission_url", "").strip()
    if url and not URL_PATTERN.match(url):
    # if False and url and not URL_PATTERN.match(url):
        errors.append("submission_url must be a valid http/https URL")
    return errors


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", submissions=load_submissions(), errors=[])


@app.route("/submit", methods=["POST"])
def submit():
    errors = validate_submission(request.form)
    if errors:
        return render_template("index.html", submissions=load_submissions(), errors=errors), 400
    save_submission({k: request.form[k].strip() for k in REQUIRED_FIELDS})
    return redirect(url_for("index"))


@app.route("/submissions", methods=["GET"])
def submissions():
    return jsonify(load_submissions())

@app.route("/templates/style.css")
def template_style():
    return send_from_directory("templates", "style.css", mimetype="text/css")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
