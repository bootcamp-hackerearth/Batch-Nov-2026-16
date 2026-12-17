from flask import Blueprint, request
from app.db import get_connection, new_id, add_log, find_ncr,change_status
from app.models import NCR
import os

ncr_bp = Blueprint("ncr", __name__, url_prefix="/api/v1/ncrs")

@ncr_bp.get("/ping")
def ping():
    return {"message": "working"}

@ncr_bp.post("")
def create_ncr():
    ncr=NCR(request.get_json(silent=True) or {})
    error =ncr.check()
    if error:
        return {"error": error}, 422

    ncr_id =new_id()
    conn =get_connection()

    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        sql ="""INSERT INTO ncr
                 (ncr_id, source, item_id, lot_id, serial_no,
                  quantity, severity, description, detected_by)
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        
        cursor.execute(sql,
            (
                ncr_id,
                ncr.source,
                ncr.item_id,
                ncr.lot_id,
                ncr.serial_no,
                ncr.quantity,
                ncr.severity,
                ncr.description,
                ncr.detected_by
            )
        )

        add_log(cursor,"ncr",ncr_id,None,"open",ncr.detected_by)
        conn.commit()

    except Exception as error:
        conn.rollback()
        return {"error": str(error)}, 500
    finally:
        conn.close()

    if ncr.severity == "critical":
        print("ALERT to Quality Manager: hold the lot for NCR", ncr_id)

    return {"ncr_id": ncr_id, "status": "open"}, 201


@ncr_bp.get("")
def list_ncrs():
    conn =get_connection()
    cursor =conn.cursor(dictionary=True, buffered=True)
    sql ="""SELECT ncr_id, item_id, severity, status,
             (SELECT COUNT(*) FROM capa WHERE capa.ncr_id = ncr.ncr_id) AS capa_count
             FROM ncr ORDER BY detected_at DESC"""

    cursor.execute(sql)
    rows =cursor.fetchall()
    conn.close()
    return {"ncrs": rows}


@ncr_bp.get("/<ncr_id>")
def get_ncr(ncr_id):
    conn =get_connection()
    cursor =conn.cursor(dictionary=True, buffered=True)

    sql ="""SELECT n.*, c.action AS containment_action, c.done_at,
             c.lot_hold,
             r.method, r.root_cause_category, r.approved_by
             FROM ncr n
             LEFT JOIN containment c ON c.ncr_id =n.ncr_id
             LEFT JOIN rca r ON r.ncr_id =n.ncr_id
             WHERE n.ncr_id =%s"""

    cursor.execute(sql, (ncr_id,))
    ncr =cursor.fetchone()
    if not ncr:
        conn.close()
        return {"error": "NCR not found"},404

    cursor.execute("SELECT * FROM capa WHERE ncr_id =%s", (ncr_id,))
    ncr["capas"] =cursor.fetchall()
    conn.close()

    return ncr


@ncr_bp.put("/<ncr_id>")
def update_ncr(ncr_id):
    data =request.get_json(silent=True) or {}
    if not data.get("description"):
        return {"error": "description is required"}, 422
    conn = get_connection()

    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        ncr =find_ncr(cursor, ncr_id)
        if not ncr:
            return {"error": "NCR not found"}, 404
        if ncr["status"] =="closed":
            return {"error": "closed NCR cannot change"},409
        
        cursor.execute("UPDATE ncr SET description =%s WHERE ncr_id =%s",
            (data["description"], ncr_id)
        )
        conn.commit()
        return {"message": "updated"}

    except Exception as error:
        conn.rollback()
        return {"error": str(error)}, 500

    finally:
        conn.close()


@ncr_bp.delete("/<ncr_id>")
def delete_ncr(ncr_id):
    conn =get_connection()
    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        ncr =find_ncr(cursor, ncr_id)
        if not ncr:
            return {"error": "NCR not found"}, 404
        if ncr["status"] !="open":
            return {"error": "only open NCR can be deleted"}, 409

        cursor.execute("DELETE FROM ncr WHERE ncr_id =%s",(ncr_id,))
        add_log(cursor, "ncr", ncr_id, "open", "deleted", "system")
        conn.commit()

        return {"message": "deleted"}

    except Exception as error:
        conn.rollback()
        return {"error": str(error)},500

    finally:
        conn.close()


@ncr_bp.post("/<ncr_id>/close")
def close_ncr(ncr_id):
    data =request.get_json(silent=True) or {}

    if data.get("actor_id") !=os.getenv("QUALITY_MANAGER_ID"):
        return {"error": "only Quality Manager can close"},403
    if not data.get("closing_note"):
        return {"error": "closing_note is required"},422

    conn =get_connection()
    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        ncr =find_ncr(cursor,ncr_id)

        if not ncr:
            return {"error": "NCR not found"},404
        sql ="""SELECT
                    (SELECT COUNT(*) FROM containment
                     WHERE ncr_id =%s AND done_at IS NOT NULL) AS contained,

                    (SELECT COUNT(*) FROM rca
                     WHERE ncr_id =%s AND approved_at IS NOT NULL) AS approved,

                    (SELECT COUNT(*) FROM capa
                     WHERE ncr_id =%s
                     AND status IN ('open', 'in_progress', 'implemented')) AS pending,

                    (SELECT COUNT(*) FROM capa
                     WHERE ncr_id =%s AND status ='verified') AS verified"""

        cursor.execute(sql, (ncr_id,ncr_id,ncr_id,ncr_id))

        check =cursor.fetchone()
        ready = (
            check["contained"]
            and check["approved"]
            and check["verified"]
        )

        if not ready or check["pending"] or ncr["status"] not in ("capa_open", "verifying"):
            return {"error": "NCR is not ready to close",
                    "details": check},422

        cursor.execute("UPDATE ncr SET closing_note =%s WHERE ncr_id =%s",
            (data["closing_note"],ncr_id))

        change_status(cursor,ncr,"closed",data["actor_id"])
        conn.commit()

        return {"status": "closed"}

    except Exception as error:
        conn.rollback()
        return {"error": str(error)}, 500

    finally:
        conn.close()