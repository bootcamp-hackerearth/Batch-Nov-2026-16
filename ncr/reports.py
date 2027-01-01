import json
from datetime import timedelta
from uuid import UUID
from ncr.config import CORRECTIVE_DUE_DAYS, PREVENTIVE_DUE_DAYS, connect_db
from ncr.containment.hold import containment_due
from ncr.lifecycle.closure import verified_effective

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

def containment_report(db_name, view):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        if view == "pending":
            # Only automatic holds have a containment record before completion.
            cursor.execute("""
                SELECT n.ncr_id, n.item_id, n.source, n.description, n.severity, n.detected_at,
                       n.detected_by, c.due_at, c.lot_hold
                FROM ncr n LEFT JOIN containment c ON c.ncr_id = n.ncr_id
                WHERE n.status = 'open' AND c.done_at IS NULL
            """)
        else:
            # The transition records who submitted the action, independently of its owner.
            cursor.execute("""
                SELECT n.ncr_id, n.item_id, n.source, n.description, c.action, c.owner,
                       c.due_at, c.done_at, c.lot_hold, t.actor AS recorded_by,
                       (n.status = 'contained' AND r.ncr_id IS NULL) AS can_add_rca
                FROM containment c JOIN ncr n ON n.ncr_id = c.ncr_id
                LEFT JOIN rca r ON r.ncr_id = n.ncr_id
                LEFT JOIN transition_log t ON t.entity = 'ncr' AND t.entity_id = n.ncr_id
                    AND t.to_status = 'contained' AND t.at = c.done_at
                WHERE c.done_at IS NOT NULL
                ORDER BY c.done_at DESC, c.containment_id DESC
            """)
        rows = cursor.fetchall()

    for row in rows:
        row["ncr_id"] = str(UUID(row["ncr_id"]))
        row["lot_hold"] = bool(row["lot_hold"])
        if view == "pending":
            detected = row.pop("detected_at")
            row["due_at"] = row["due_at"] or containment_due(row["severity"], detected)
        else:
            row["can_add_rca"] = bool(row["can_add_rca"])
            row["late"] = row["done_at"] > row["due_at"]
            row["done_at"] = row["done_at"].isoformat() + "Z"
        row["due_at"] = row["due_at"].isoformat(timespec="microseconds") + "Z"

    if view == "pending":
        rows.sort(key=lambda row: (row["due_at"], row["severity"] != "critical", row["ncr_id"]))
    return rows

def analysis_rows(cursor):
    # A contained NCR without an analysis belongs in the Pending RCA queue.
    cursor.execute("""
        SELECT n.ncr_id, n.item_id, n.source, n.description, n.severity, n.detected_by,
               n.status AS ncr_status, n.repeat_flag, c.action, c.owner, c.done_at,
               r.method, r.problem_statement, r.cause_chain, r.root_cause_category,
               r.created_by, r.created_at, r.status AS rca_status, r.approved_by, r.approved_at
        FROM ncr n
        LEFT JOIN containment c ON c.ncr_id = n.ncr_id
        LEFT JOIN rca r ON r.ncr_id = n.ncr_id
        WHERE r.ncr_id IS NOT NULL OR (n.status = 'contained' AND c.done_at IS NOT NULL)
        ORDER BY COALESCE(r.created_at, c.done_at) DESC, n.ncr_id DESC
    """)
    reports = cursor.fetchall()
    for row in reports:
        row["can_add_capa"] = (row["rca_status"] == "approved" and row["approved_at"] is not None
                               and row["ncr_status"] in ("investigating", "capa_open"))
        if row["can_add_capa"]:
            approval = row["approved_at"].date()
            row["due_limits"] = {
                "corrective": (approval + timedelta(days=CORRECTIVE_DUE_DAYS)).isoformat(),
                "preventive": (approval + timedelta(days=PREVENTIVE_DUE_DAYS)).isoformat(),
            }
        row["ncr_id"] = str(UUID(row["ncr_id"]))
        row["repeat_flag"] = bool(row["repeat_flag"])
        if row["cause_chain"] is not None:
            row["cause_chain"] = json.loads(row["cause_chain"])
        for key in ("done_at", "created_at", "approved_at"):
            if row[key] is not None:
                row[key] = row[key].isoformat() + "Z"
    return reports

def active_users(cursor):
    cursor.execute("SELECT user_id, name FROM users WHERE is_active = TRUE ORDER BY user_id")
    return cursor.fetchall()

def rca_report(db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        reports = analysis_rows(cursor)
        users = active_users(cursor)
        cursor.execute("""
            SELECT user_id, name FROM users
            WHERE is_active = TRUE AND `role` = 'quality_engineer' ORDER BY user_id
        """)
        approvers = cursor.fetchall()
    return {"reports": reports, "approvers": approvers, "users": users}

def capa_report(db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        reports = analysis_rows(cursor)
        users = active_users(cursor)
        cursor.execute("""
            SELECT ncr_id, capa_id, type, action, owner, due_date, status, implemented_at,
                   evidence_ref, implementation_evidence_ref, effectiveness_check_due, effectiveness_result, verified_by,
                   verified_at, UTC_DATE() AS today
            FROM capa ORDER BY due_date, capa_id
        """)
        actions = cursor.fetchall()

    # Keep sibling actions together even when a failed check invalidates the RCA.
    by_ncr = {row["ncr_id"]: row for row in reports}
    for row in reports:
        row["capas"] = []
    for action in actions:
        report = by_ncr[str(UUID(action.pop("ncr_id")))]
        action["capa_id"] = str(UUID(action["capa_id"]))
        today = action.pop("today")
        pending = action["status"] in ("open", "in_progress")
        action["days_left"] = (action["due_date"] - today).days if pending else None
        action["can_implement"] = pending and report["can_add_capa"] and report["ncr_status"] == "capa_open"
        check = action["effectiveness_check_due"]
        action["check_days_left"] = (
            (check - today).days if action["status"] == "implemented" and check is not None else None
        )
        action["can_check_effectiveness"] = (
            action["status"] == "implemented" and report["ncr_status"] == "verifying"
            and check is not None and today >= check
        )
        for key in ("due_date", "effectiveness_check_due"):
            if action[key] is not None:
                action[key] = action[key].isoformat()
        for key in ("implemented_at", "verified_at"):
            if action[key] is not None:
                action[key] = action[key].isoformat() + "Z"
        report["capas"].append(action)

    return {"reports": [row for row in reports if row["capas"] or row["can_add_capa"]], "users": users}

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


def register_report(db_name):
    """Build the dashboard and register from one snapshot, including all sibling actions."""
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("""
            SELECT n.ncr_id, n.item_id, i.description AS item_name, n.source, n.description,
                   n.severity, n.status, n.detected_by, n.detected_at, n.quantity, n.lot_id, n.serial_no,
                   n.closed_at, n.closed_by, n.closing_note, c.action AS containment, c.done_at,
                   c.owner, c.lot_hold, r.status AS rca_status, r.approved_at, r.approved_by,
                   r.problem_statement, r.root_cause_category, r.cause_chain, UTC_TIMESTAMP(6) AS now_utc
            FROM ncr n JOIN item_master i ON i.item_id = n.item_id
            LEFT JOIN containment c ON c.ncr_id = n.ncr_id
            LEFT JOIN rca r ON r.ncr_id = n.ncr_id
            ORDER BY n.detected_at DESC, n.ncr_id DESC
        """)
        reports = {row["ncr_id"]: row for row in cursor.fetchall()}
        for row in reports.values():
            row["capas"] = []
        cursor.execute("""
            SELECT ncr_id, capa_id, action, type, owner, due_date, status, implemented_at,
                   effectiveness_check_due, effectiveness_result, evidence_ref,
                   implementation_evidence_ref, verified_by
            FROM capa ORDER BY due_date, capa_id
        """)
        for action in cursor.fetchall():
            row = reports[action.pop("ncr_id")]
            today = row["now_utc"].date()
            action["overdue"] = action["status"] in ("open", "in_progress") and action["due_date"] < today
            action["can_verify"] = bool(row["status"] == "verifying" and action["status"] == "implemented"
                                        and action["effectiveness_check_due"] and action["effectiveness_check_due"] <= today)
            action["capa_id"] = str(UUID(action["capa_id"]))
            for key in ("due_date", "effectiveness_check_due"):
                if action[key]:
                    action[key] = action[key].isoformat()
            if action["implemented_at"]:
                action["implemented_at"] = action["implemented_at"].isoformat() + "Z"
            row["capas"].append(action)

    for row in reports.values():
        row["ncr_id"] = str(UUID(row["ncr_id"]))
        if row["lot_id"]:
            row["lot_id"] = str(UUID(row["lot_id"]))
        if row["cause_chain"]:
            row["cause_chain"] = json.loads(row["cause_chain"])
        due = containment_due(row["severity"], row["detected_at"])
        row["containment_due"] = due.isoformat() + "Z"
        now = row.pop("now_utc")
        row["late_hold"] = row["status"] == "open" and now > due
        row["can_close"] = bool(row["status"] == "verifying" and row["done_at"]
                                and row["rca_status"] == "approved" and row["approved_at"] and row["approved_by"]
                                and row["capas"] and all(map(verified_effective, row["capas"])))
        for key in ("detected_at", "closed_at", "approved_at", "done_at"):
            if row[key]:
                row[key] = row[key].isoformat() + "Z"
    return list(reports.values())
