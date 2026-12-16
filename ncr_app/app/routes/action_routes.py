import json
import os
from datetime import datetime, timedelta
from flask import Blueprint, request
from app.db import get_connection, find_ncr, change_status, missing_fields

action_bp =Blueprint("action", __name__, url_prefix="/api/v1/ncrs")
@action_bp.post("/<ncr_id>/containment")
def add_containment(ncr_id):
    data =request.get_json(silent=True) or {}

    if missing_fields(data, ["action", "owner"]):
        return {"error": "action and owner are required"}, 422

    conn =get_connection()
    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        ncr =find_ncr(cursor, ncr_id)
        if not ncr:
            return {"error": "NCR not found"},404

        if ncr["status"] !="open":
            return {"error": "NCR is not open"},409

        hours =24 if ncr["severity"]=="critical" else 72
        late =datetime.now() > ncr["detected_at"] + timedelta(hours=hours)

        lot_hold = ncr["severity"] =="critical" or bool(data.get("lot_hold"))
        sql ="""INSERT INTO containment (ncr_id, action, owner, done_at,
                 lot_hold)
                 VALUES (%s, %s, %s, NOW(), %s)"""

        cursor.execute(sql, (ncr_id, data["action"], data["owner"], lot_hold))
        change_status(cursor, ncr, "contained", data["owner"])
        conn.commit()
        return {"status": "contained", "late": late}

    except Exception as error:
        conn.rollback()
        return {"error": str(error)}, 500

    finally:
        conn.close()
