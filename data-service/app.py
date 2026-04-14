import os
import boto3
from flask import Flask, request, jsonify
from botocore.exceptions import ClientError

app = Flask(__name__)

TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "campus-buzz-submissions")
REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-2")

dynamodb = boto3.resource("dynamodb", region_name=REGION)
table = dynamodb.Table(TABLE_NAME)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "data-service"})


@app.route("/records", methods=["POST"])
def create_record():
    data = request.get_json()
    if not data or "submission_id" not in data:
        return jsonify({"error": "submission_id is required"}), 400
    try:
        table.put_item(Item=data)
        return jsonify({"message": "Record created", "submission_id": data["submission_id"]}), 201
    except ClientError as e:
        return jsonify({"error": str(e)}), 500


@app.route("/records/<submission_id>", methods=["GET"])
def get_record(submission_id):
    try:
        response = table.get_item(Key={"submission_id": submission_id})
        item = response.get("Item")
        if not item:
            return jsonify({"error": "Record not found"}), 404
        return jsonify(item), 200
    except ClientError as e:
        return jsonify({"error": str(e)}), 500


@app.route("/records/<submission_id>", methods=["PUT"])
def update_record(submission_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No update data provided"}), 400
    try:
        update_expr_parts = []
        expr_attr_values = {}
        expr_attr_names = {}
        for key, value in data.items():
            if key == "submission_id":
                continue
            safe_key = f"#attr_{key}"
            val_key = f":val_{key}"
            update_expr_parts.append(f"{safe_key} = {val_key}")
            expr_attr_values[val_key] = value
            expr_attr_names[safe_key] = key
        if not update_expr_parts:
            return jsonify({"error": "No valid fields to update"}), 400
        table.update_item(
            Key={"submission_id": submission_id},
            UpdateExpression="SET " + ", ".join(update_expr_parts),
            ExpressionAttributeValues=expr_attr_values,
            ExpressionAttributeNames=expr_attr_names,
        )
        return jsonify({"message": "Record updated", "submission_id": submission_id}), 200
    except ClientError as e:
        return jsonify({"error": str(e)}), 500


@app.route("/records", methods=["GET"])
def list_records():
    try:
        response = table.scan()
        items = response.get("Items", [])
        items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return jsonify(items), 200
    except ClientError as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003)
