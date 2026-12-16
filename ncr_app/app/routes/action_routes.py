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


@action_bp.post("/<ncr_id>/rca")
def save_rca(ncr_id):

    data =request.get_json(silent=True) or {}
    names =["method","problem_statement","cause_chain","root_cause_category"]

    if missing_fields(data, names):
        return {"error": "all RCA fields are required"},422
    
    if not isinstance(data["cause_chain"], list):
        return {"error":"cause_chain must be a list"},422

    if data["method"] =="5why" and len(data["cause_chain"]) < 3:
        return {"error": "5why needs at least 3 causes"},422

    conn =get_connection()

    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        ncr =find_ncr(cursor, ncr_id)

        if not ncr:
            return {"error": "NCR not found"},404

        if ncr["status"] not in ("contained", "investigating"):
            return {"error":"RCA not allowed in this status"}, 409

        cursor.execute("DELETE FROM rca WHERE ncr_id =%s", (ncr_id,))
        sql = """INSERT INTO rca
                 (ncr_id,method,problem_statement,cause_chain,root_cause_category)
                 VALUES (%s,%s,%s,%s,%s)"""
        cursor.execute(sql,
            (
                ncr_id,
                data["method"],
                data["problem_statement"],
                json.dumps(data["cause_chain"]),
                data["root_cause_category"]
            )
        )

        change_status(cursor,ncr,"investigating","system")
        conn.commit()
        return {"status": "investigating"},201
    
    except Exception as error:
        conn.rollback()
        return {"error": str(error)},500

    finally:
        conn.close()


@action_bp.post("/<ncr_id>/rca/approve")
def approve_rca(ncr_id):
    data =request.get_json(silent=True) or {}
    approver =data.get("approver_id")
    conn =get_connection()

    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        ncr =find_ncr(cursor, ncr_id)

        if not ncr:
            return {"error": "NCR not found"},404
        if approver !=os.getenv("QUALITY_ENGINEER_ID") or approver ==ncr["detected_by"]:
            return {"error": "not allowed to approve"},403

        cursor.execute("SELECT * FROM rca WHERE ncr_id =%s",(ncr_id,))

        if not cursor.fetchone() or ncr["status"] !="investigating":
            return {"error": "no RCA waiting for approval"},409

        cursor.execute("""UPDATE rca SET approved_by =%s, approved_at = NOW()
               WHERE ncr_id =%s""", (approver, ncr_id))
        cursor.execute("SAVEPOINT before_repeat")

        try:
            sql ="""SELECT COUNT(*) AS total
                     FROM ncr
                     JOIN rca ON rca.ncr_id = ncr.ncr_id
                     WHERE ncr.ncr_id <> %s
                     AND ncr.item_id =(SELECT item_id FROM ncr WHERE ncr_id =%s)
                     AND rca.root_cause_category =(SELECT root_cause_category
                        FROM rca WHERE ncr_id =%s)
                     AND ncr.detected_at >= NOW() - INTERVAL 180 DAY"""
            cursor.execute(sql, (ncr_id, ncr_id, ncr_id))

            if cursor.fetchone()["total"] > 0:
                cursor.execute("UPDATE ncr SET repeat_flag =TRUE WHERE ncr_id =%s",(ncr_id,))

        except Exception:
            cursor.execute("ROLLBACK TO SAVEPOINT before_repeat")

        conn.commit()
        return {"status": ncr["status"]}

    except Exception as error:
        conn.rollback()
        return {"error": str(error)},500

    finally:
        conn.close()

