
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone

from database import SessionLocal
from models import NCR, RCA


rca_approval_bp = Blueprint(
    "rca_approval",
    __name__
)


@rca_approval_bp.route(
    "/<ncr_id>/rca/approve",
    methods=["POST"]
)
def approve_rca(ncr_id):

    data = request.get_json(silent=True)

    # Validate request body
    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object"
        }), 400

    approver_id = data.get("approver_id")

    if not isinstance(approver_id, str) or not approver_id.strip():
        return jsonify({
            "error": "approver_id is required"
        }), 400

    db = SessionLocal()

    try:
        # Find NCR
        ncr = db.query(NCR).filter(
            NCR.ncr_id == ncr_id
        ).first()

        if not ncr:
            return jsonify({
                "error": "NCR not found"
            }), 404

        # Check whether RCA exists
        rca = db.query(RCA).filter(
            RCA.ncr_id == ncr_id
        ).first()

        if not rca:
            return jsonify({
                "error": "RCA not found"
            }), 409

        # Creator cannot approve their own NCR
        if approver_id.strip() == ncr.detected_by:
            return jsonify({
                "error": "NCR creator cannot approve their own RCA"
            }), 403

        # Save approval details
        rca.approved_by = approver_id.strip()
        rca.approved_at = datetime.now(timezone.utc)

        db.commit()

        return jsonify({
            "status": "approved"
        }), 200

    except SQLAlchemyError:
        db.rollback()

        return jsonify({
            "error": "Failed to approve RCA"
        }), 500

    finally:
        db.close()
