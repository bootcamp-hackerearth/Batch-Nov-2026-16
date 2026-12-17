from datetime import date, datetime, timedelta
from flask import Blueprint, request
from app.db import get_connection,new_id,find_ncr,add_log,change_status,missing_fields

def find_capa(cursor, capa_id):
    cursor.execute(
        "SELECT * FROM capa WHERE capa_id = %s",
        (capa_id,)
    )
    return cursor.fetchone()

capa_bp =Blueprint("capa", __name__, url_prefix="/api/v1/ncrs")
@capa_bp.post("/<ncr_id>/capas")
def add_capa(ncr_id):
    data =request.get_json(silent=True) or {}

    if missing_fields(data, ["type","action","owner","due_date"]):
        return {"error": "type, action, owner and due_date are required"},422
    if data["type"] not in ("corrective", "preventive"):
        return {"error": "invalid type"},422

    try:
        due_date =date.fromisoformat(data["due_date"])
    except (ValueError, TypeError):
        return {"error": "due_date must be YYYY-MM-DD"}, 422

    conn =get_connection()
    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        ncr =find_ncr(cursor, ncr_id)
        if not ncr:
            return {"error": "NCR not found"},404

        cursor.execute("SELECT approved_at FROM rca WHERE ncr_id =%s", (ncr_id,))
        rca =cursor.fetchone()

        if not rca or not rca["approved_at"] or ncr["status"] =="closed":
            return {"error": "approved RCA and open NCR needed"},409

        days =30 if data["type"] =="corrective" else 60

        if due_date > rca["approved_at"].date() + timedelta(days=days):
            return {"error": "due_date is beyond the allowed period"},422

        capa_id =new_id()
        sql ="""INSERT INTO capa(capa_id, ncr_id, type, action, owner, due_date)
                 VALUES (%s,%s,%s,%s,%s,%s)"""
        cursor.execute(sql,
            (
                capa_id,
                ncr_id,
                data["type"],
                data["action"],
                data["owner"],
                due_date
            )
        )

        add_log(cursor,"capa",capa_id,None,"open",data["owner"])
        change_status(cursor,ncr,"capa_open",data["owner"])
        conn.commit()

        return {"capa_id": capa_id},201

    except Exception as error:
        conn.rollback()
        return {"error": str(error)},500

    finally:
        conn.close()


@capa_bp.post("/capas/<capa_id>/implement")
def implement_capa(capa_id):
    data =request.get_json(silent=True) or {}

    try:
        implemented_at =datetime.fromisoformat(data.get("implemented_at", ""))
    except (ValueError, TypeError):
        return {"error": "valid implemented_at is required"},422

    conn =get_connection()
    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        capa =find_capa(cursor, capa_id)

        if not capa:
            return {"error": "CAPA not found"},404
        if capa["status"] not in ("open", "in_progress"):
            return {"error": "CAPA is not open"}, 409

        sql ="""UPDATE capa SET status = 'implemented',implemented_at =%s,evidence_ref =%s
                WHERE capa_id =%s"""

        cursor.execute(sql,(implemented_at, data.get("evidence_ref"), capa_id))

        add_log(cursor,"capa",capa_id,capa["status"],"implemented",capa["owner"])

        sql = """SELECT COUNT(*) AS total
                 FROM capa
                 WHERE ncr_id =%s
                 AND status IN ('open', 'in_progress')"""

        cursor.execute(sql,(capa["ncr_id"],))
        pending =cursor.fetchone()["total"]

        ncr =find_ncr(cursor, capa["ncr_id"])
        if pending ==0 and ncr["status"] =="capa_open":
            change_status(cursor,ncr,"verifying",capa["owner"])

        conn.commit()
        return {"status": "implemented"}

    except Exception as error:
        conn.rollback()
        return {"error": str(error)},500

    finally:
        conn.close()


@capa_bp.post("/capas/<capa_id>/effectiveness")
def check_effectiveness(capa_id):
    data =request.get_json(silent=True) or {}
    result =data.get("result")

    if result not in ("effective", "not_effective"):
        return {"error": "result must be effective or not_effective"},422

    conn = get_connection()
    try:
        cursor =conn.cursor(dictionary=True, buffered=True)
        capa =find_capa(cursor, capa_id)

        if not capa:
            return {"error": "CAPA not found"},404
        if capa["status"] !="implemented":
            return {"error": "CAPA is not implemented"},409

        new_status ="verified" if result =="effective" else "closed"
        sql ="""UPDATE capa
                 SET status =%s,
                     effectiveness_result =%s,
                     evidence_ref = COALESCE(%s, evidence_ref)
                 WHERE capa_id =%s"""
        cursor.execute(sql,(new_status,result,data.get("evidence_ref"),capa_id))

        add_log(cursor,"capa",capa_id,"implemented",new_status,"system")
        conn.commit()

        return {"status": new_status}

    except Exception as error:
        conn.rollback()
        return {"error": str(error)},500

    finally:
        conn.close()