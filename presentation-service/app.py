import os
import requests
from flask import Flask, request, render_template, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "campus-buzz-secret-key"

WORKFLOW_URL = os.environ.get("WORKFLOW_URL", "http://workflow:5002")
DATA_URL = os.environ.get("DATA_URL", "http://data:5003")


@app.route("/")
def index():
    return render_template("submit.html")


@app.route("/submit", methods=["POST"])
def submit():
    submission = {
        "title": request.form.get("title", "").strip(),
        "description": request.form.get("description", "").strip(),
        "location": request.form.get("location", "").strip(),
        "date": request.form.get("date", "").strip(),
        "organiser": request.form.get("organiser", "").strip(),
    }
    try:
        resp = requests.post(f"{WORKFLOW_URL}/submit", json=submission, timeout=15)
        data = resp.json()
        submission_id = data.get("submission_id", "unknown")
        flash(f"Event submitted successfully! Submission ID: {submission_id}", "success")
        return redirect(url_for("view_result", submission_id=submission_id))
    except requests.RequestException as e:
        flash(f"Submission failed: {str(e)}", "error")
        return redirect(url_for("index"))


@app.route("/results")
def results():
    try:
        resp = requests.get(f"{DATA_URL}/records", timeout=10)
        records = resp.json() if resp.status_code == 200 else []
    except requests.RequestException:
        records = []
    return render_template("results.html", records=records, single=False)


@app.route("/results/<submission_id>")
def view_result(submission_id):
    try:
        resp = requests.get(f"{DATA_URL}/records/{submission_id}", timeout=10)
        if resp.status_code == 200:
            record = resp.json()
        else:
            record = None
    except requests.RequestException:
        record = None
    return render_template("results.html", record=record, single=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
