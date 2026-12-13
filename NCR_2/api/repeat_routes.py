
from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify

from extensions import db
from intake.ncr import NCR
from rca.rca import RCA
from config import Config


repeat_bp = Blueprint("repeat", __name__)


@repeat_bp.route("/ncrs/repeats", methods=["GET"])
def get_repeat_ncrs():

    cutoff_date = (
        datetime.now(timezone.utc).replace(tzinfo=None)
        - timedelta(days=Config.REPEAT_WINDOW_DAYS)
    )

    # Get NCRs detected within the repeat window
    recent_ncrs = NCR.query.filter(
        NCR.detected_at >= cutoff_date
    ).all()

    repeat_groups = {}

    for ncr in recent_ncrs:

        rca = db.session.get(RCA, ncr.ncr_id)

        if not rca or not rca.root_cause_category:
            continue

        key = (ncr.item_id, rca.root_cause_category)

        repeat_groups.setdefault(key, []).append(ncr)

    repeat_records = []

    for (item_id, category), ncr_list in repeat_groups.items():

        if len(ncr_list) < 2:
            continue

        for ncr in ncr_list:

            if not ncr.repeat_flag:
                ncr.repeat_flag = True

            repeat_records.append({
                "ncr_id": ncr.ncr_id,
                "item_id": ncr.item_id,
                "root_cause_category": category,
                "detected_at": ncr.detected_at.isoformat(),
                "repeat_flag": True
            })

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to generate repeat NCR report"
        }), 500

    return jsonify({
        "repeat_window_days": Config.REPEAT_WINDOW_DAYS,
        "total_repeat_ncrs": len(repeat_records),
        "repeat_ncrs": repeat_records
    }), 200
