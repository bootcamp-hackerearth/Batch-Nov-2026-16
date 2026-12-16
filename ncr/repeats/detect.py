from uuid import UUID
from ncr.config import REPEAT_WINDOW_DAYS, connect_db

def matching_groups(cursor, days, item_id=None):
    # The item comes from intake, but the cause is known only after an RCA is saved.
    sql = """
        SELECT n.ncr_id, n.item_id, r.root_cause_category
        FROM ncr n JOIN rca r ON n.ncr_id = r.ncr_id
        WHERE n.detected_at >= UTC_TIMESTAMP(6) - INTERVAL %s DAY
          AND r.status <> 'needs_revision'
    """
    params = (days,)

    if item_id is not None:
        sql += " AND n.item_id = %s"
        params += (item_id,)
    cursor.execute(sql + " ORDER BY n.item_id, r.root_cause_category, n.detected_at, n.ncr_id", params)
    groups = {}

    for row in cursor.fetchall():
        key = (row["item_id"], row["root_cause_category"])
        groups.setdefault(key, []).append(row["ncr_id"])
    return {key: ids for key, ids in groups.items() if len(ids) > 1}

def refresh_repeats(cursor, item_id=None):
    # Recheck both sides of a match when a cause changes or a report ages out.
    groups = matching_groups(cursor, REPEAT_WINDOW_DAYS, item_id)

    if item_id is None:
        cursor.execute("UPDATE ncr SET repeat_flag = FALSE WHERE repeat_flag = TRUE")
    else:
        cursor.execute("UPDATE ncr SET repeat_flag = FALSE WHERE item_id = %s AND repeat_flag = TRUE", (item_id,))

    for ids in groups.values():
        cursor.executemany("UPDATE ncr SET repeat_flag = TRUE WHERE ncr_id = %s", [(id_,) for id_ in ids])

def repeat_report(db_name, days):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        groups = matching_groups(cursor, days)
        
    return [
        {"item_id": item, "category": category, "ncr_ids": [str(UUID(value)) for value in ids]}
        for (item, category), ids in groups.items()
    ]