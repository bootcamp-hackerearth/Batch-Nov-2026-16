
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError

from database import SessionLocal
from models import NCR, RCA


rca_bp = Blueprint("rca", __name__)


ALLOWED_METHODS = ["5why", "fishbone"]

ALLOWED_CATEGORIES = [
    "man",
    "machine",
    "material",
    "method",
    "measurement",
    "environment"
]


@rca_bp.route(
    "/<ncr_id>/rca",
    methods=["POST"]
)
def save_rca(ncr_id):

    data = request.get_json(silent=True)

    # Validate request body
    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object"
        }), 400

    # Validate required fields
    required_fields = [
        "method",
        "problem_statement",
        "cause_chain",
        "root_cause_category"
    ]

    for field in required_fields:
        if field not in data or data[field] is None or data[field] == "":
            return jsonify({
                "error": f"{field} is required"
            }), 400

    # Validate RCA method
    if data["method"] not in ALLOWED_METHODS:
        return jsonify({
            "error": "method must be 5why or fishbone"
        }), 422

    # Validate problem statement
    if not isinstance(data["problem_statement"], str) or not data["problem_statement"].strip():
        return jsonify({
            "error": "problem_statement must be a non-empty string"
        }), 422

    # Validate cause chain
    if not isinstance(data["cause_chain"], list):
        return jsonify({
            "error": "cause_chain must be a list"
        }), 422

    if not all(
        isinstance(cause, str) and cause.strip()
        for cause in data["cause_chain"]
    ):
        return jsonify({
            "error": "cause_chain must contain non-empty text entries"
        }), 422

    # TDD rule: 5why requires at least 3 causes
    if data["method"] == "5why" and len(data["cause_chain"]) < 3:
        return jsonify({
            "error": "cause_chain must contain at least 3 entries for 5why"
        }), 422

    # Validate root cause category
    if data["root_cause_category"] not in ALLOWED_CATEGORIES:
        return jsonify({
            "error": "Invalid root_cause_category"
        }), 422

    db = SessionLocal()

    try:
        # Check whether NCR exists
        ncr = db.query(NCR).filter(
            NCR.ncr_id == ncr_id
        ).first()

        if not ncr:
            return jsonify({
                "error": "NCR not found"
            }), 404

        # Check whether RCA already exists
        existing_rca = db.query(RCA).filter(
            RCA.ncr_id == ncr_id
        ).first()

        if existing_rca:
            return jsonify({
                "error": "RCA already recorded"
            }), 409

        # Create RCA record
        rca = RCA(
            ncr_id=ncr_id,
            method=data["method"],
            problem_statement=data["problem_statement"],
            cause_chain=data["cause_chain"],
            root_cause_category=data["root_cause_category"]
        )

        # Update NCR status
        ncr.status = "investigating"

        db.add(rca)
        db.commit()

        return jsonify({
            "status": "investigating"
        }), 201

    except SQLAlchemyError:
        db.rollback()

        return jsonify({
            "error": "Failed to save RCA"
        }), 500

    finally:
        db.close()
