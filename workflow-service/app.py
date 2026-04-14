import os
import json
import uuid
from datetime import datetime, timezone

import boto3
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

DATA_URL = os.environ.get("DATA_URL", "http://data:5003")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-2")

sns_client = boto3.client("sns", region_name=REGION)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "workflow-service"})


@app.route("/submit", methods=["POST"])
def submit():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No submission data provided"}), 400

    submission_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    record = {
        "submission_id": submission_id,
        "title": data.get("title", ""),
        "description": data.get("description", ""),
        "location": data.get("location", ""),
        "date": data.get("date", ""),
        "organiser": data.get("organiser", ""),
        "status": "PENDING",
        "category": "",
        "priority": "",
        "note": "",
        "created_at": created_at,
    }

    try:
        resp = requests.post(f"{DATA_URL}/records", json=record, timeout=10)
        if resp.status_code != 201:
            return jsonify({"error": "Failed to create record in Data Service"}), 500
    except requests.RequestException as e:
        return jsonify({"error": f"Data Service unavailable: {str(e)}"}), 503

    try:
        message = {
            "submission_id": submission_id,
            "title": data.get("title", ""),
            "description": data.get("description", ""),
            "location": data.get("location", ""),
            "date": data.get("date", ""),
            "organiser": data.get("organiser", ""),
        }
        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Message=json.dumps(message),
            Subject="NewSubmission",
        )
    except Exception as e:
        app.logger.error(f"SNS publish failed: {str(e)}")
        return jsonify({
            "submission_id": submission_id,
            "warning": "Submission saved but background processing may be delayed",
        }), 202

    return jsonify({"submission_id": submission_id, "status": "PENDING"}), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)
