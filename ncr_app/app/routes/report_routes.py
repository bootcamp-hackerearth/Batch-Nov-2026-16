from flask import Blueprint, request
from app.db import get_connection

report_bp = Blueprint("report",__name__,url_prefix="/api/v1/reports")
@report_bp.get("/summary")
def summary():
    conn =get_connection()
    cursor =conn.cursor(dictionary=True, buffered=True)
    cursor.execute("""SELECT severity, status,
                      COUNT(*) AS total,
                      SUM(quantity) AS quantity
                      FROM ncr
                      GROUP BY severity, status""")

    rows =cursor.fetchall()
    conn.close()
    return {"summary": rows}