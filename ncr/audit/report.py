import csv
from datetime import datetime, timezone
from io import StringIO
from uuid import UUID

from ncr.config import connect_db
from ncr.exceptions import ReportError

PAGE_SIZE = 20

# The log is authoritative. Keep an entry even if the related item or user is missing.
SOURCE = """
    FROM transition_log t
    LEFT JOIN capa c ON t.entity = 'capa' AND c.capa_id = t.entity_id
    LEFT JOIN ncr n ON n.ncr_id = IF(t.entity = 'ncr', t.entity_id, c.ncr_id)
    LEFT JOIN users u ON u.user_id = t.actor
"""
FIELDS = """
    SELECT t.id, t.at, t.entity, t.entity_id, t.from_status, t.to_status,
           t.actor, u.name AS actor_name, n.item_id,
           IF(t.entity = 'ncr', t.entity_id, c.ncr_id) AS ncr_id
"""


def timestamp(value):
    try:
        instant = datetime.fromisoformat(value)
        if instant.tzinfo is not None:
            return instant.astimezone(timezone.utc).replace(tzinfo=None)
    except (ValueError, OverflowError):
        pass
    raise ReportError("Choose a valid date range with a time zone.", "INVALID_DATES")


def audit_filters(args):
    clauses, params = [], []
    entity = args.get("entity", "all")
    if entity not in ("all", "ncr", "capa"):
        raise ReportError("Choose all, ncr or capa.", "INVALID_ENTITY")
    if entity != "all":
        clauses.append("t.entity = %s")
        params.append(entity)
    for key, column in (("actor", "t.actor"), ("status", "t.to_status")):
        if args.get(key):
            clauses.append(column + " = %s")
            params.append(args[key])
    term = args.get("q", "").strip()
    if term:
        clauses.append("""(LOCATE(%s, n.item_id) OR LOCATE(%s, t.entity_id)
                           OR LOCATE(%s, c.ncr_id))""")
        compact = term.replace("-", "").lower()
        params.extend([term, compact or term, compact or term])
    # The browser sends local midnight and the following day's midnight in UTC.
    start = timestamp(args["start"]) if args.get("start") else None
    end = timestamp(args["end"]) if args.get("end") else None
    if start and end and start >= end:
        raise ReportError("The start date must not follow the end date.", "INVALID_DATES")
    if start:
        clauses.append("t.at >= %s")
        params.append(start)
    if end:
        clauses.append("t.at < %s")
        params.append(end)
    return (" WHERE " + " AND ".join(clauses) if clauses else ""), tuple(params)


def public_entry(row):
    row["at"] = row["at"].isoformat(timespec="microseconds") + "Z"
    row["entity_id"] = str(UUID(row["entity_id"]))
    if row["ncr_id"]:
        row["ncr_id"] = str(UUID(row["ncr_id"]))
    return row


def audit_report(db_name, args):
    where, params = audit_filters(args)
    page = args.get("page", "1")
    if not page.isascii() or not page.isdecimal() or len(page) > 9 or int(page) < 1:
        raise ReportError("Choose a positive page number.", "INVALID_PAGE")
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT COUNT(*) AS total " + SOURCE + where, params)
        total = cursor.fetchone()["total"]
        page = min(int(page), max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE))
        cursor.execute(FIELDS + SOURCE + where + " ORDER BY t.at DESC, t.id DESC LIMIT %s OFFSET %s",
                       params + (PAGE_SIZE, (page - 1) * PAGE_SIZE))
        entries = [public_entry(row) for row in cursor.fetchall()]
        # Include historical actors even when their accounts have since been deactivated.
        cursor.execute("SELECT DISTINCT actor FROM transition_log ORDER BY actor")
        actors = [row["actor"] for row in cursor.fetchall()]
        cursor.execute("SELECT DISTINCT entity, to_status FROM transition_log ORDER BY to_status")
        statuses = sorted({row["to_status"] for row in cursor.fetchall()
                           if args.get("entity", "all") in ("all", row["entity"])})
    return {"entries": entries, "total": total, "page": page, "page_size": PAGE_SIZE,
            "actors": actors, "statuses": statuses}


def audit_history(db_name, ncr_id):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute(FIELDS + SOURCE + """
            WHERE (t.entity = 'ncr' AND t.entity_id = %s) OR c.ncr_id = %s
            ORDER BY t.at, t.id
        """, (ncr_id, ncr_id))
        return [public_entry(row) for row in cursor.fetchall()]


def csv_value(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def audit_csv(db_name, args):
    where, params = audit_filters(args)

    def rows():
        with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
            cursor.execute(FIELDS + SOURCE + where + " ORDER BY t.at DESC, t.id DESC", params)
            output = StringIO()
            writer = csv.writer(output)
            writer.writerow(["Audit ID", "Timestamp (UTC)", "Item", "Entity", "NCR ID", "CAPA ID",
                             "Previous status", "New status", "User ID", "User name"])
            yield output.getvalue()
            while batch := cursor.fetchmany(500):
                output.seek(0)
                output.truncate()
                for row in batch:
                    entry = public_entry(row)
                    values = [entry["id"], entry["at"], entry["item_id"], entry["entity"].upper(),
                              entry["ncr_id"], entry["entity_id"] if entry["entity"] == "capa" else "",
                              entry["from_status"], entry["to_status"], entry["actor"], entry["actor_name"]]
                    writer.writerow(map(csv_value, values))
                yield output.getvalue()

    return rows()
