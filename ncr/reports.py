from uuid import UUID
from ncr.config import connect_db
from ncr.containment.hold import containment_due

def list_ncrs(db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("""
            SELECT ncr_id, item_id, source, description, severity, status, detected_by, detected_at
            FROM ncr ORDER BY detected_at DESC, ncr_id DESC
        """)
        reports = cursor.fetchall()

    for report in reports:
        report["ncr_id"] = str(UUID(report["ncr_id"]))
        report["detected_at"] = report["detected_at"].isoformat() + "Z"
    return reports

def ncr_count(db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT COUNT(*) AS total FROM ncr")
        return cursor.fetchone()

def overdue_report(db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("""
            SELECT n.ncr_id, n.detected_at, n.severity, c.due_at, c.done_at, UTC_TIMESTAMP(6) AS now_utc
            FROM ncr n LEFT JOIN containment c ON n.ncr_id = c.ncr_id
            WHERE c.done_at IS NULL OR c.done_at > c.due_at
            ORDER BY n.detected_at""")
        late = []

        for row in cursor.fetchall():
            # A missing containment row still has a deadline based on detection.
            deadline = row["due_at"] or containment_due(row["severity"], row["detected_at"])

            if (row["done_at"] or row["now_utc"]) > deadline:
                late.append({
                    "ncr_id": str(UUID(row["ncr_id"])), "due_at": deadline.isoformat() + "Z",
                    "completed": row["done_at"] is not None,
                })
        cursor.execute("""
            SELECT capa_id, ncr_id, owner, due_date FROM capa
            WHERE status IN ('open', 'in_progress') AND due_date < UTC_DATE() ORDER BY due_date
        """)
        actions = cursor.fetchall()

    for row in actions:
        row["capa_id"] = str(UUID(row["capa_id"]))
        row["ncr_id"] = str(UUID(row["ncr_id"]))
        row["due_date"] = row["due_date"].isoformat()
        
    return {"late_containment": late, "overdue_capas": actions}
