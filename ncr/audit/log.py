def protect_log(cursor):
    # Direct SQL must follow the same append-only rule as the API.
    for operation in ("UPDATE", "DELETE"):
        cursor.execute(f"""
            CREATE TRIGGER IF NOT EXISTS prevent_log_{operation.lower()}
            BEFORE {operation} ON transition_log FOR EACH ROW
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit entries cannot be changed'
        """)