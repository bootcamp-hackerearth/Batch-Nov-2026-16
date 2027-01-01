from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
import mysql.connector
import pytest
from ncr.app import create_app
from ncr.config import DB_NAME, TEST_DB_NAME, connect_db
from ncr.jobs import run_checks
from ncr.setup_db import MANUFACTURING_ITEMS, setup_database

API = "/api/v1"
ENGINEER = "QE001"
OWNER = "DO001"
MANAGER = "QM001"
CLOSE = {"actor_id": "QM001", "closing_note": "Inspection confirms the fix."}
RCA = {
    "actor_id": ENGINEER,
    "method": "5why", "problem_statement": "Two parts cracked at inspection today.",
    "cause_chain": ["High pressure", "Stuck valve", "Debris"], "root_cause_category": "machine",
}

@pytest.fixture(scope="module")
def db_name():
    if not DB_NAME or not TEST_DB_NAME:
        pytest.fail("Set DB_NAME and TEST_DB_NAME in ncr/.env before running the MySQL tests.")

    if not TEST_DB_NAME.endswith("_test") or TEST_DB_NAME.casefold() == DB_NAME.casefold():
        pytest.fail("TEST_DB_NAME must be a separate database ending in _test.")
    setup_database(TEST_DB_NAME)
    return TEST_DB_NAME

@pytest.fixture
def client(db_name):
    app = create_app(db_name)
    app.testing = True
    return app.test_client()

def query(client, sql, *params):
    with connect_db(client.application.config["DB_NAME"]) as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(sql, params)
            if sql.startswith("SELECT"):
                return cursor.fetchall()
            connection.commit()

def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

def create(client, severity="major", item="ITM-1003"):
    response = client.post(API + "/ncrs", json={
        "source": "final", "item_id": item, "lot_id": str(uuid4()),
        "quantity": 2, "severity": severity, "description": "Crack", "detected_by": "INS001",
    })
    assert response.status_code == 201
    return response.json["ncr_id"]

def contain(client, ncr):
    return client.post(f"{API}/ncrs/{ncr}/containment",
                       json={"actor_id": ENGINEER, "action": "Isolate lot", "owner": "DO001", "lot_hold": False})

def investigate(client, ncr):
    assert contain(client, ncr).status_code == 200
    response = client.post(f"{API}/ncrs/{ncr}/rca", json=RCA)
    assert response.status_code == 201

def approve(client, ncr):
    return client.post(f"{API}/ncrs/{ncr}/rca/approve", json={"approver_id": "QE002"})

def add_action(client, ncr):
    return client.post(f"{API}/ncrs/{ncr}/capas", json={
        "actor_id": ENGINEER, "type": "corrective", "action": "Clean valve", "owner": "DO001",
        "due_date": (now().date() + timedelta(days=5)).isoformat(),
    })

def open_action(client):
    ncr = create(client)
    investigate(client, ncr)
    assert approve(client, ncr).status_code == 200
    response = add_action(client, ncr)
    assert response.status_code == 201
    return ncr, response.json["capa_id"]

def implement(client, capa, when):
    return client.post(f"{API}/capas/{capa}/implement", json={
        "actor_id": OWNER, "implemented_at": when.isoformat(), "evidence_ref": "work-order-1",
    })

def due_action(client):
    ncr, capa = open_action(client)
    # Place approval and implementation in the past without changing the server clock.
    query(client, "UPDATE rca SET approved_at = %s WHERE ncr_id = %s", now() - timedelta(days=91), UUID(ncr).hex)
    response = implement(client, capa, now())
    assert response.status_code == 200
    assert response.json["effectiveness_check_due"] == (now().date() + timedelta(days=90)).isoformat()
    query(client, "UPDATE capa SET implemented_at = %s WHERE capa_id = %s", now() - timedelta(days=90), UUID(capa).hex)
    return ncr, capa

def verify(client, capa, result="effective", actor=OWNER):
    return client.post(f"{API}/capas/{capa}/effectiveness",
                       json={"actor_id": actor, "result": result, "evidence_ref": "inspection-2"})

def inbox(client, actor, ncr):
    response = client.get(API + "/notifications", query_string={"actor_id": actor})
    assert response.status_code == 200
    return [row for row in response.json if row["ncr_id"] == ncr]

def test_item_catalogue_and_intake(client):
    response = client.get(API + "/items")
    assert response.status_code == 200
    items = response.json
    ids = [row["item_id"] for row in items]
    assert ids == sorted(set(ids))
    for item_id, description, family in MANUFACTURING_ITEMS:
        assert {"item_id": item_id, "description": description, "item_family": family} in items

    ncr = create(client, item=" ITM-1006 ")
    assert query(client, "SELECT item_id FROM ncr WHERE ncr_id = %s", UUID(ncr).hex) == [{"item_id": "ITM-1006"}]

def test_unknown_item_rejected_before_hold(client):
    lot = uuid4()
    response = client.post(API + "/ncrs", json={
        "source": "incoming", "item_id": "ITM-UNKNOWN", "lot_id": str(lot), "quantity": 1,
        "severity": "critical", "description": "Crack", "detected_by": "INS001",
    })
    assert response.status_code == 422 and response.json["code"] == "INVALID_NCR"
    assert query(client, "SELECT ncr_id FROM ncr WHERE lot_id = %s", lot.hex) == []

def test_t01_invalid_transition(client):
    ncr = create(client)
    response = client.post(f"{API}/ncrs/{ncr}/close", json=CLOSE)
    assert response.status_code == 409
    assert query(client, "SELECT status FROM ncr WHERE ncr_id = %s", UUID(ncr).hex) == [{"status": "open"}]
    assert query(client, "SELECT id FROM transition_log WHERE entity_id = %s", UUID(ncr).hex) == []

def test_t02_capa_before_rca(client):
    ncr = create(client)
    response = add_action(client, ncr)
    assert response.status_code == 422
    assert response.json["code"] == "RCA_NOT_APPROVED"
    assert query(client, "SELECT capa_id FROM capa WHERE ncr_id = %s", UUID(ncr).hex) == []

def test_close_before_verification(client):
    ncr = create(client)
    url = f"{API}/ncrs/{ncr}/close"

    def rejected(expected_status, expected_code, actor=MANAGER):
        response = client.post(url, json=dict(CLOSE, actor_id=actor))
        assert response.status_code == expected_status
        assert response.json["code"] == expected_code

    rejected(409, "INVALID_TRANSITION", OWNER)
    assert contain(client, ncr).status_code == 200
    rejected(403, "ACTOR_DENIED", OWNER)
    rejected(422, "RCA_NOT_APPROVED")
    assert client.post(f"{API}/ncrs/{ncr}/rca", json=RCA).status_code == 201
    rejected(422, "RCA_NOT_APPROVED")
    assert approve(client, ncr).status_code == 200
    rejected(422, "CAPA_REQUIRED")
    assert add_action(client, ncr).status_code == 201
    rejected(403, "ACTOR_DENIED", OWNER)
    rejected(422, "CAPA_UNVERIFIED")
    stored = query(client, "SELECT status, closed_at, closing_note FROM ncr WHERE ncr_id = %s", UUID(ncr).hex)
    assert stored == [{"status": "capa_open", "closed_at": None, "closing_note": None}]
    assert not query(client, "SELECT id FROM transition_log WHERE entity_id = %s AND to_status = 'closed'", UUID(ncr).hex)


def test_t03_close_blocked(client):
    ncr, first = open_action(client)
    second = add_action(client, ncr).json["capa_id"]
    query(client, "UPDATE rca SET approved_at = %s WHERE ncr_id = %s", now() - timedelta(days=91), UUID(ncr).hex)
    assert implement(client, first, now()).status_code == 200
    query(client, "UPDATE capa SET implemented_at = %s WHERE capa_id = %s", now() - timedelta(days=90), UUID(first).hex)
    assert implement(client, second, now()).status_code == 200
    assert verify(client, first).status_code == 200
    response = client.post(f"{API}/ncrs/{ncr}/close", json=CLOSE)
    assert response.status_code == 422
    assert response.json["code"] == "CAPA_UNVERIFIED"
    assert query(client, "SELECT status FROM ncr WHERE ncr_id = %s", UUID(ncr).hex)[0]["status"] == "verifying"

def test_t04_critical_notification(client):
    ncr = create(client, "critical")
    alerts = inbox(client, MANAGER, ncr)
    assert len(alerts) == 1 and alerts[0]["type"] == "critical"
    row = query(client, """SELECT n.status, n.detected_at, c.lot_hold, c.done_at, c.due_at
        FROM ncr n JOIN containment c ON n.ncr_id = c.ncr_id WHERE n.ncr_id = %s""", UUID(ncr).hex)[0]
    sent = datetime.fromisoformat(alerts[0]["sent_at"]).replace(tzinfo=None)
    assert timedelta() <= sent - row["detected_at"] <= timedelta(minutes=1)
    assert row["status"] == "open" and row["lot_hold"] and not row["done_at"]
    assert row["due_at"] - row["detected_at"] == timedelta(hours=24)
    assert contain(client, ncr).status_code == 200
    holds = query(client, "SELECT lot_hold, done_at FROM containment WHERE ncr_id = %s", UUID(ncr).hex)
    assert len(holds) == 1 and holds[0]["lot_hold"] and holds[0]["done_at"]

def test_t05_repeat_detection(client):
    item = "ITM-1001"
    first = create(client, item=item)
    investigate(client, first)
    query(client, "UPDATE ncr SET detected_at = %s WHERE ncr_id = %s", now() - timedelta(days=120), UUID(first).hex)
    other = create(client, item="ITM-1002")
    investigate(client, other)
    second = create(client, item=item)
    investigate(client, second)
    # Previous test runs may have added other NCRs for the same catalogue items.
    groups = client.get(API + "/reports/repeats?days=180").json
    matches = [row for row in groups if row["item_id"] == item and row["category"] == "machine"]
    assert len(matches) == 1
    assert [key for key in matches[0]["ncr_ids"] if key in (first, second, other)] == [first, second]
    recent = client.get(API + "/reports/repeats?days=60").json
    assert all(first not in row["ncr_ids"] for row in recent)
    rows = query(client, "SELECT repeat_flag FROM ncr WHERE ncr_id IN (%s, %s)", UUID(first).hex, UUID(second).hex)
    assert len(rows) == 2 and all(row["repeat_flag"] for row in rows)

def test_t06_effectiveness_reminder(client, db_name):
    ncr, capa = due_action(client)
    run_checks(db_name)
    run_checks(db_name)
    tasks = inbox(client, OWNER, ncr)
    assert len(tasks) == 1 and tasks[0]["type"] == "effectiveness" and tasks[0]["capa_id"] == capa

def test_t07_overdue_capa(client, db_name):
    ncr, capa = open_action(client)
    query(client, "UPDATE capa SET due_date = %s WHERE capa_id = %s", now().date() - timedelta(days=1), UUID(capa).hex)
    run_checks(db_name)
    run_checks(db_name)
    tasks = inbox(client, MANAGER, ncr)
    assert len(tasks) == 1 and tasks[0]["type"] == "overdue" and tasks[0]["capa_id"] == capa
    assert capa in [row["capa_id"] for row in client.get(API + "/reports/overdue").json["overdue_capas"]]

def test_t08_audit_trail(client):
    ncr, capa = due_action(client)
    assert verify(client, capa).status_code == 200
    response = client.post(f"{API}/ncrs/{ncr}/close", json=CLOSE)
    assert response.status_code == 200 and response.json == {"status": "closed"}
    rows = query(client, """SELECT entity, from_status, to_status, actor, at FROM transition_log
        WHERE entity_id IN (%s, %s) ORDER BY id""", UUID(ncr).hex, UUID(capa).hex)
    assert [(r["entity"], r["from_status"], r["to_status"], r["actor"]) for r in rows] == [
        ("ncr", "open", "contained", "QE001"),
        ("ncr", "contained", "investigating", "QE001"),
        ("ncr", "investigating", "capa_open", "QE001"),
        ("capa", "open", "implemented", "DO001"),
        ("ncr", "capa_open", "verifying", "DO001"),
        ("capa", "implemented", "verified", "DO001"),
        ("capa", "verified", "closed", "QM001"),
        ("ncr", "verifying", "closed", "QM001"),
    ]
    assert all(row["at"] for row in rows)
    row = query(client, "SELECT closing_note, closed_by, closed_at FROM ncr WHERE ncr_id = %s", UUID(ncr).hex)[0]
    assert row["closing_note"] == CLOSE["closing_note"] and row["closed_by"] == "QM001" and row["closed_at"]

def can_add_rca(client, ncr):
    response = client.get(API + "/reports/containment?view=history")
    assert response.status_code == 200
    row, = [row for row in response.json if row["ncr_id"] == ncr]
    return row["can_add_rca"]

def rca_rows(client, ncr):
    response = client.get(API + "/reports/rca")
    assert response.status_code == 200
    return [row for row in response.json["reports"] if row["ncr_id"] == ncr]

def test_rca_report(client):
    ncr = create(client, severity="critical")
    assert rca_rows(client, ncr) == []
    assert contain(client, ncr).status_code == 200
    row, = rca_rows(client, ncr)
    assert row["rca_status"] is None and row["cause_chain"] is None
    assert row["severity"] == "critical" and row["detected_by"] == "INS001"
    assert row["owner"] == OWNER and row["action"] == "Isolate lot" and row["done_at"].endswith("Z")
    result = client.get(API + "/reports/rca").json
    engineers = {user["user_id"] for user in result["approvers"]}
    assert {"QE001", "QE002"} <= engineers
    assert not engineers.intersection({"INS001", MANAGER, OWNER})

    assert client.post(f"{API}/ncrs/{ncr}/rca", json=RCA).status_code == 201
    row, = rca_rows(client, ncr)
    assert row["rca_status"] == "pending" and row["approved_at"] is None
    assert row["created_by"] == ENGINEER and row["created_at"].endswith("Z")
    for field in ("method", "root_cause_category", "problem_statement", "cause_chain"):
        assert row[field] == RCA[field]
    assert isinstance(row["repeat_flag"], bool)
    assert approve(client, ncr).status_code == 200
    row, = rca_rows(client, ncr)
    assert row["rca_status"] == "approved" and row["approved_by"] == "QE002"
    assert row["approved_at"].endswith("Z")

def test_add_rca_from_containment_history(client):
    ncr = create(client)
    assert contain(client, ncr).status_code == 200
    assert can_add_rca(client, ncr) is True
    assert client.post(f"{API}/ncrs/{ncr}/rca", json=RCA).status_code == 201
    assert can_add_rca(client, ncr) is False
    assert client.post(f"{API}/ncrs/{ncr}/rca", json=RCA).status_code == 409
    assert approve(client, ncr).status_code == 200
    assert can_add_rca(client, ncr) is False

def capa_rows(client, ncr):
    response = client.get(API + "/reports/capa")
    assert response.status_code == 200
    assert OWNER in {user["user_id"] for user in response.json["users"]}
    return [row for row in response.json["reports"] if row["ncr_id"] == ncr]

def test_capa_report_multiple_actions(client):
    ncr = create(client)
    investigate(client, ncr)
    assert capa_rows(client, ncr) == []
    assert approve(client, ncr).status_code == 200
    row, = capa_rows(client, ncr)
    assert row["can_add_capa"] and row["capas"] == []
    assert rca_rows(client, ncr)[0]["can_add_capa"]
    first = add_action(client, ncr).json["capa_id"]
    second = client.post(f"{API}/ncrs/{ncr}/capas", json={
        "actor_id": ENGINEER, "owner": "DO002", "action": "Schedule inspections",
        "type": "preventive", "due_date": (now().date() + timedelta(days=45)).isoformat(),
    }).json["capa_id"]
    row, = capa_rows(client, ncr)
    assert row["can_add_capa"] and row["ncr_status"] == "capa_open"
    assert [a["capa_id"] for a in row["capas"]] == [first, second]
    assert all(a["can_implement"] for a in row["capas"])
    assert implement(client, first, now()).status_code == 200
    row, = capa_rows(client, ncr)
    done, pending = row["capas"]
    assert done["implemented_at"].endswith("Z") and done["evidence_ref"] == "work-order-1"
    assert not done["can_implement"] and done["days_left"] is None
    assert not done["can_check_effectiveness"] and pending["can_implement"]
    assert row["can_add_capa"]
    assert implement(client, second, now()).status_code == 200
    row, = capa_rows(client, ncr)
    assert row["ncr_status"] == "verifying" and not row["can_add_capa"]
    assert not rca_rows(client, ncr)[0]["can_add_capa"]
    assert all(not a["can_implement"] for a in row["capas"])

def test_rework_after_failed_verification(client):
    ncr, capa = due_action(client)
    assert capa_rows(client, ncr)[0]["capas"][0]["can_check_effectiveness"]
    assert verify(client, capa, actor="DO002").status_code == 403
    assert verify(client, capa, "not_effective").json == {"status": "in_progress"}
    row = query(client, "SELECT status, approved_at, approved_by FROM rca WHERE ncr_id = %s", UUID(ncr).hex)[0]
    assert row == {"status": "needs_revision", "approved_at": None, "approved_by": None}
    assert rca_rows(client, ncr)[0]["rca_status"] == "needs_revision"
    row, = capa_rows(client, ncr)
    assert not row["can_add_capa"] and not row["capas"][0]["can_implement"]
    assert row["capas"][0]["effectiveness_result"] == "not_effective"
    assert row["capas"][0]["implementation_evidence_ref"] == "work-order-1"
    assert row["capas"][0]["evidence_ref"] == "inspection-2"
    assert can_add_rca(client, ncr) is False
    assert approve(client, ncr).status_code == 409
    assert add_action(client, ncr).status_code == 422
    assert implement(client, capa, now()).status_code == 409

    revised = dict(RCA, root_cause_category="method")
    response = client.post(f"{API}/ncrs/{ncr}/rca", json=revised)
    assert response.status_code == 201
    assert rca_rows(client, ncr)[0]["rca_status"] == "pending"
    assert not capa_rows(client, ncr)[0]["capas"][0]["can_implement"]
    assert approve(client, ncr).json == {"status": "capa_open"}
    assert capa_rows(client, ncr)[0]["capas"][0]["can_implement"]
    assert implement(client, capa, now()).status_code == 200
    row = query(client, """SELECT status, effectiveness_result, verified_by, verified_at
        FROM capa WHERE capa_id = %s""", UUID(capa).hex)[0]
    assert row == {"status": "implemented", "effectiveness_result": None, "verified_by": None, "verified_at": None}
    action, = capa_rows(client, ncr)[0]["capas"]
    assert action["implementation_evidence_ref"] is None and action["check_days_left"] == 90
    assert verify(client, capa).status_code == 409

def test_close_permissions_and_prerequisites(client):
    ncr, capa = due_action(client)
    assert capa_rows(client, ncr)[0]["capas"][0]["check_days_left"] == 0
    assert verify(client, capa).status_code == 200
    action, = capa_rows(client, ncr)[0]["capas"]
    assert action["implementation_evidence_ref"] == "work-order-1"
    assert action["evidence_ref"] == "inspection-2"
    assert action["check_days_left"] is None and not action["can_check_effectiveness"]
    url = f"{API}/ncrs/{ncr}/close"
    for actor in ("DO001", "UNKNOWN"):
        assert client.post(url, json=dict(CLOSE, actor_id=actor)).status_code == 403
    assert client.post(url, json=dict(CLOSE, closing_note=" ")).status_code == 422
    query(client, "UPDATE rca SET approved_at = NULL WHERE ncr_id = %s", UUID(ncr).hex)
    response = client.post(url, json=CLOSE)
    assert response.status_code == 422 and response.json["code"] == "RCA_NOT_APPROVED"
    query(client, "UPDATE containment SET done_at = NULL WHERE ncr_id = %s", UUID(ncr).hex)
    assert client.post(url, json=CLOSE).json["code"] == "CONTAINMENT_REQUIRED"
    assert query(client, "SELECT closed_at FROM ncr WHERE ncr_id = %s", UUID(ncr).hex) == [{"closed_at": None}]

def test_implementation_time(client):
    _, capa = open_action(client)
    for delta in (-1, 1):
        assert implement(client, capa, now() + timedelta(days=delta)).status_code == 422
    assert implement(client, capa, now()).status_code == 200

def test_late_containment_is_saved(client):
    ncr = create(client)
    query(client, "UPDATE ncr SET detected_at = %s WHERE ncr_id = %s", now() - timedelta(days=4), UUID(ncr).hex)
    result = contain(client, ncr)
    assert result.status_code == 422 and result.json == {"status": "contained", "late": True}
    assert can_add_rca(client, ncr) is True
    rows = client.get(API + "/reports/overdue").json["late_containment"]
    assert any(row["ncr_id"] == ncr and row["completed"] for row in rows)

def test_missing_actor_and_bad_requests(client):
    ncr = create(client)
    response = client.post(f"{API}/ncrs/{ncr}/containment", json={
        "action": "Isolate lot", "owner": OWNER, "lot_hold": False,
    })
    assert response.status_code == 403 and response.json["code"] == "ACTOR_REQUIRED"
    assert client.get(API + "/notifications").status_code == 403
    assert client.get(API + "/reports/repeats?days=-1").status_code == 422
    assert client.post(API + "/ncrs", data="{", content_type="application/json").json["code"] == "INVALID_JSON"
    assert client.get(API + "/notifications", query_string={"actor_id": "missing"}).status_code == 403

def test_mysql_audit_log_is_append_only(client):
    ncr = create(client)
    assert contain(client, ncr).status_code == 200
    for command in ("UPDATE transition_log SET actor = 'changed'", "DELETE FROM transition_log"):
        with pytest.raises(mysql.connector.Error) as error:
            query(client, command + " WHERE entity_id = %s", UUID(ncr).hex)
        assert error.value.sqlstate == "45000"

def test_critical_intake_without_manager(client):
    lot = uuid4()
    before = query(client, "SELECT COUNT(*) AS total FROM containment")
    assert query(client, "SELECT user_id FROM users WHERE user_id = 'QM001' AND is_active = TRUE")
    # Restore the test manager even if an assertion fails.
    query(client, "UPDATE users SET is_active = FALSE WHERE user_id = %s", "QM001")
    try:
        assert client.get(API + "/notifications", query_string={"actor_id": MANAGER}).status_code == 403
        response = client.post(API + "/ncrs", json={
            "source": "incoming", "item_id": "ITM-1003", "lot_id": str(lot), "quantity": 1, "severity": "critical",
            "description": "Crack", "detected_by": "INS001",
        })
        assert response.status_code == 503
        assert query(client, "SELECT ncr_id FROM ncr WHERE lot_id = %s", lot.hex) == []
        assert query(client, "SELECT COUNT(*) AS total FROM containment") == before
    finally:
        query(client, "UPDATE users SET is_active = TRUE WHERE user_id = %s", "QM001")


def test_audit_report_history_filters_and_export(client):
    import csv
    from io import StringIO

    ncr, capa = due_action(client)
    assert verify(client, capa).status_code == 200
    url = API + "/reports/audit"
    history = client.get(f"{url}/{ncr}").json
    assert [row["to_status"] for row in history] == [
        "contained", "investigating", "capa_open", "implemented", "verifying", "verified"
    ]
    assert all(row["ncr_id"] == ncr and row["item_id"] == "ITM-1003" for row in history)
    assert history[3]["at"] == history[4]["at"] and history[3]["id"] < history[4]["id"]
    assert history[-1]["entity_id"] == capa and history[-1]["actor_name"]
    report = client.get(url, query_string={"q": ncr}).json
    assert report["entries"] == history[::-1] and report["total"] == 6
    assert client.get(url, query_string={"q": capa}).json["total"] == 2
    assert client.get(url, query_string={"q": ncr, "entity": "ncr"}).json["total"] == 4
    filters = {"q": ncr, "entity": "capa", "actor": OWNER, "status": "verified",
               "start": history[-1]["at"]}
    assert client.get(url, query_string=filters).json["entries"] == [history[-1]]
    export = client.get(url + ".csv", query_string=filters)
    assert export.mimetype == "text/csv"
    entry, = csv.DictReader(StringIO(export.get_data(as_text=True)))
    assert entry["NCR ID"] == ncr and entry["CAPA ID"] == capa
    assert entry["Timestamp (UTC)"] == history[-1]["at"]
    assert not client.get(url, query_string={"q": ncr, "end": history[0]["at"]}).json["entries"]


def test_audit_pagination_includes_all_related_actions(client):
    import csv
    from io import StringIO

    ncr, first = open_action(client)
    actions = [first] + [add_action(client, ncr).json["capa_id"] for _ in range(17)]
    for action in actions:
        assert implement(client, action, now()).status_code == 200
    url = API + "/reports/audit"
    page1, page2 = [client.get(url, query_string={"q": ncr, "page": page}).json for page in (1, 2)]
    assert page1["total"] == 22 and len(page1["entries"]) == 20
    assert page2["page"] == 2 and len(page2["entries"]) == 2
    assert page1["entries"] + page2["entries"] == client.get(f"{url}/{ncr}").json[::-1]
    export = client.get(url + ".csv", query_string={"q": ncr, "page": 2})
    assert len(list(csv.DictReader(StringIO(export.get_data(as_text=True))))) == 22


def test_register_and_multi_action_closure(client):
    ncr, first = open_action(client)
    second = add_action(client, ncr).json["capa_id"]

    def report():
        response = client.get(API + "/reports/register")
        assert response.status_code == 200
        return next(row for row in response.json if row["ncr_id"] == ncr)

    for capa in [first, second]:
        implemented = client.post(f"{API}/capas/{capa}/implement",
                                  json={"actor_id": OWNER, "evidence_ref": "WO-10"})
        assert implemented.status_code == 200
        query(client, "UPDATE capa SET implemented_at = %s WHERE capa_id = %s",
              now() - timedelta(days=91), UUID(capa).hex)

    assert verify(client, first).status_code == 200
    assert not report()["can_close"]
    assert client.post(f"{API}/ncrs/{ncr}/close", json=CLOSE).status_code == 422
    assert {a["status"] for a in report()["capas"]} == {"implemented", "verified"}
    assert verify(client, second).status_code == 200
    assert report()["can_close"]
    assert client.post(f"{API}/ncrs/{ncr}/close", json=CLOSE).status_code == 200
    row = report()
    assert row["closed_by"] == MANAGER and row["closing_note"] == CLOSE["closing_note"]
    assert not row["can_close"] and all(a["status"] == "closed" for a in row["capas"])
    trail = client.get(f"{API}/reports/audit/{ncr}").json
    assert [e["entity"] for e in trail[-3:]] == ["capa", "capa", "ncr"]
    assert all(e["to_status"] == "closed" and e["actor"] == MANAGER for e in trail[-3:])
    assert client.post(f"{API}/ncrs/{ncr}/close", json=CLOSE).status_code == 409


def test_inbox_read_state_is_per_recipient(client):
    ncr = create(client, "critical")
    alert, = inbox(client, MANAGER, ncr)
    assert not alert["is_read"] and not alert["resolved"]
    body = {"notification_id": alert["notification_id"], "read": True}
    url = API + "/notifications/read"
    assert client.post(url, json=dict(body, actor_id=OWNER)).status_code == 200
    assert not inbox(client, MANAGER, ncr)[0]["is_read"]
    assert client.post(url, json=dict(body, actor_id=MANAGER)).status_code == 200
    assert inbox(client, MANAGER, ncr)[0]["is_read"]
    assert client.post(url, json=dict(body, actor_id=MANAGER, read=False)).status_code == 200
    assert not inbox(client, MANAGER, ncr)[0]["is_read"]
    assert client.post(url, json={"actor_id": MANAGER, "read": True}).status_code == 422
    assert contain(client, ncr).status_code == 200
    assert inbox(client, MANAGER, ncr)[0]["resolved"]
    users = client.get(API + "/users").json
    assert any(u["role"] == "quality_manager" and u["unread"] > 0 for u in users)


def test_no_reminder_until_all_actions_implemented(client, db_name):
    ncr, first = open_action(client)
    second = add_action(client, ncr).json["capa_id"]
    assert implement(client, first, now()).status_code == 200
    query(client, "UPDATE capa SET implemented_at = %s WHERE capa_id = %s",
          now() - timedelta(days=91), UUID(first).hex)
    run_checks(db_name)
    assert not inbox(client, OWNER, ncr)
    assert implement(client, second, now()).status_code == 200
    run_checks(db_name)
    assert inbox(client, OWNER, ncr)[0]["capa_id"] == first


def test_old_rca_does_not_allow_backdating(client):
    ncr, capa = open_action(client)
    query(client, "UPDATE rca SET approved_at = %s WHERE ncr_id = %s", now() - timedelta(days=10), UUID(ncr).hex)
    assert implement(client, capa, now() - timedelta(days=2)).status_code == 422
    response = client.post(f"{API}/ncrs/{ncr}/capas", json={
        "actor_id": ENGINEER, "owner": OWNER, "action": "Check gauge", "type": "corrective",
        "due_date": (now().date() - timedelta(days=1)).isoformat(),
    })
    assert response.status_code == 422
