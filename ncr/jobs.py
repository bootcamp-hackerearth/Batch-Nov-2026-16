from ncr.config import DB_NAME, connect_db
from ncr.notifications import notify, notify_managers
from ncr.repeats.detect import refresh_repeats

def run_checks(db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        # Include earlier dates so a missed daily run does not lose a reminder.
        cursor.execute("""
            SELECT c.ncr_id, c.capa_id, c.owner, c.implemented_at
            FROM capa c JOIN ncr n ON n.ncr_id = c.ncr_id
            WHERE n.status = 'verifying' AND c.status = 'implemented' AND c.effectiveness_result IS NULL
                AND c.effectiveness_check_due <= UTC_DATE() FOR UPDATE
        """)
        for row in cursor.fetchall():
            notify(cursor, "effectiveness", row["owner"], row["ncr_id"],
                   "Record the effectiveness result and attach evidence.", row["capa_id"], row["implemented_at"])

        cursor.execute("""
            SELECT ncr_id, capa_id, due_date FROM capa
            WHERE status IN ('open', 'in_progress') AND due_date < UTC_DATE() FOR UPDATE
        """)
        for row in cursor.fetchall():
            notify_managers(cursor, "overdue", row["ncr_id"], "CAPA implementation is overdue.",
                            row["capa_id"], row["due_date"])

        refresh_repeats(cursor)
        connection.commit()

if __name__ == "__main__":
    run_checks(DB_NAME)