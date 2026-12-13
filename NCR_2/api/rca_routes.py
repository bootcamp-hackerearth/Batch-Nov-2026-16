
from flask import Blueprint, request, jsonify

from extensions import db
from intake.ncr import NCR
from rca.rca import RCA


rca_bp = Blueprint("rca", __name__)

ALLOWED_METHODS = {"5why", "fishbone"}

ALLOWED_CATEGORIES = {
    "man",
    "machine",
    "material",
    "method",
    "measurement",
    "environment"
}


@rca_bp.route("/ncrs/<string:ncr_id>/rca", methods=["POST"])
def create_rca(ncr_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON object is required"}), 422

    required_fields = [
        "method",
        "problem_statement",
        "cause_chain",
        "root_cause_category"
    ]

    missing_fields = [
        field for field in required_fields
        if field not in data or data[field] is None or data[field] == ""
    ]

    if missing_fields:
        return jsonify({
            "error": "Missing required fields",
            "fields": missing_fields
        }), 422

    ncr = db.session.get(NCR, ncr_id)

    if not ncr:
        return jsonify({"error": "NCR not found"}), 404

    if db.session.get(RCA, ncr_id):
        return jsonify({"error": "RCA already exists for this NCR"}), 409

    method = data["method"]
    cause_chain = data["cause_chain"]
    category = data["root_cause_category"]

    if method not in ALLOWED_METHODS:
        return jsonify({"error": "Invalid RCA method"}), 422

    if not isinstance(cause_chain, list):
        return jsonify({"error": "cause_chain must be a list"}), 422

    if method == "5why" and len(cause_chain) < 3:
        return jsonify({
            "error": "5-Why analysis requires at least 3 causes"
        }), 422

    if not all(isinstance(cause, str) and cause.strip() for cause in cause_chain):
        return jsonify({"error": "Every cause must be a non-empty string"}), 422

    if category not in ALLOWED_CATEGORIES:
        return jsonify({"error": "Invalid root cause category"}), 422

    rca = RCA(
        ncr_id=ncr_id,
        method=method,
        problem_statement=data["problem_statement"],
        cause_chain=cause_chain,
        root_cause_category=category
    )

    try:
        db.session.add(rca)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create RCA"}), 500

    return jsonify({
        "message": "RCA created successfully",
        "ncr_id": ncr_id,
        "method": rca.method,
        "root_cause_category": rca.root_cause_category
    }), 201
