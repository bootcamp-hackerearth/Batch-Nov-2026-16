
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone, timedelta

from database import SessionLocal
from models import NCR, RCA


repeat_report_bp = Blueprint(
    "repeat_report",
    __name__
)


@repeat_report_bp.route(
    "/repeats",
    methods=["GET"]
)
def get_repeat_ncrs():

    days = request.args.get("days", default=180, type=int)

    if days <= 0:
        return jsonify({
            "error": "days must be a positive integer"
        }), 400

    db = SessionLocal()

    try:
        # Calculate reporting period
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)

        # Find NCRs detected within the reporting period
        # Only open and closed NCRs are considered
        records = (
            db.query(NCR, RCA)
            .join(RCA, NCR.ncr_id == RCA.ncr_id)
            .filter(
                NCR.detected_at >= cutoff_date,
                NCR.status.in_(["open", "closed"])
            )
            .all()
        )

        # Group NCRs by item_id and root cause category
        repeat_groups = {}

        for ncr, rca in records:

            key = (
                ncr.item_id,
                rca.root_cause_category
            )

            if key not in repeat_groups:
                repeat_groups[key] = []

            repeat_groups[key].append(ncr.ncr_id)

        # Return only groups containing multiple NCRs
        response = []

        for (item_id, category), ncr_ids in repeat_groups.items():

            if len(ncr_ids) >= 2:
                response.append({
                    "item_id": item_id,
                    "category": category,
                    "ncr_ids": ncr_ids
                })

        return jsonify(response), 200

    except SQLAlchemyError:
        db.rollback()

        return jsonify({
            "error": "Failed to generate repeat NCR report"
        }), 500

    finally:
        db.close()
