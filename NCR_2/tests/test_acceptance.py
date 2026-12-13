
from containment.hold import LotHold
from notifications.notification import Notification

from datetime import date, datetime, timedelta, timezone

from extensions import db
from intake.ncr import NCR
from rca.rca import RCA
from capa.capa import CAPA
from audit.log import TransitionLog


def test_T01_invalid_ncr_closure(client):
    # Create an NCR in open status
    ncr = NCR(
        source="incoming",
        item_id="TEST-PUMP-001",
        lot_id="TEST-LOT-001",
        quantity=1,
        severity="major",
        description="Test defect",
        detected_by="Tester",
        status="open"
    )

    db.session.add(ncr)
    db.session.flush()

    # Add an RCA so the closure endpoint reaches its status validation
    rca = RCA(
        ncr_id=ncr.ncr_id,
        method="5why",
        problem_statement="Test problem",
        cause_chain=["Cause 1", "Cause 2", "Cause 3"],
        root_cause_category="material"
    )

    db.session.add(rca)

    # Add a verified CAPA
    capa = CAPA(
        ncr_id=ncr.ncr_id,
        type="corrective",
        action="Replace defective material",
        owner="Quality Engineer",
        due_date=date.today(),
        status="verified",
        effectiveness_check_due=date.today()
    )

    db.session.add(capa)
    db.session.commit()

    ncr_id = ncr.ncr_id

    # Attempt to close an NCR directly from open status
    response = client.post(
        f"/api/v1/ncrs/{ncr_id}/close",
        json={"actor": "Quality_Manager"}
    )

    assert response.status_code == 409

    # Verify that NCR status did not change
    saved_ncr = db.session.get(NCR, ncr_id)
    assert saved_ncr.status == "open"

    # Verify that no transition log was created
    logs = TransitionLog.query.filter_by(
        entity_id=ncr_id
    ).all()

    assert len(logs) == 0


def test_T02_capa_before_rca(client):

    ncr = NCR(
        source="incoming",
        item_id="TEST-PUMP-002",
        lot_id="TEST-LOT-002",
        quantity=1,
        severity="major",
        description="Test defect without RCA",
        detected_by="Tester",
        status="contained"
    )

    db.session.add(ncr)
    db.session.commit()

    response = client.post(
        f"/api/v1/ncrs/{ncr.ncr_id}/capa",
        json={
            "type": "corrective",
            "action": "Replace defective material",
            "owner": "Quality Engineer",
            "due_date": date.today().isoformat()
        }
    )

    assert response.status_code == 422

    capa = CAPA.query.filter_by(
        ncr_id=ncr.ncr_id
    ).first()

    assert capa is None


def test_T03_close_blocked_if_capa_not_verified(client):

    ncr = NCR(
        source="incoming",
        item_id="TEST-PUMP-003",
        lot_id="TEST-LOT-003",
        quantity=1,
        severity="major",
        description="Test defect with unverified CAPA",
        detected_by="Tester",
        status="verifying"
    )

    db.session.add(ncr)
    db.session.flush()

    rca = RCA(
        ncr_id=ncr.ncr_id,
        method="5why",
        problem_statement="Test problem",
        cause_chain=["Cause 1", "Cause 2", "Cause 3"],
        root_cause_category="material"
    )

    capa = CAPA(
        ncr_id=ncr.ncr_id,
        type="corrective",
        action="Replace defective material",
        owner="Quality Engineer",
        due_date=date.today(),
        status="implemented",
        effectiveness_check_due=date.today()
    )

    db.session.add_all([rca, capa])
    db.session.commit()

    response = client.post(
        f"/api/v1/ncrs/{ncr.ncr_id}/close",
        json={"actor": "Quality_Manager"}
    )

    assert response.status_code == 422

    saved_ncr = db.session.get(NCR, ncr.ncr_id)
    assert saved_ncr.status == "verifying"

    logs = TransitionLog.query.filter_by(
        entity_id=ncr.ncr_id
    ).all()

    assert len(logs) == 0


def test_T04_critical_ncr_creates_automatic_hold_and_notification(client):
    response = client.post(
        "/api/v1/ncrs",
        json={
            "source": "incoming",
            "item_id": "PUMP-T04",
            "lot_id": "LOT-T04",
            "quantity": 5,
            "severity": "critical",
            "description": "Critical pump leakage detected",
            "detected_by": "Aravind"
        }
    )

    assert response.status_code == 201

    data = response.get_json()
    ncr_id = data["ncr_id"]

    assert data["automatic_lot_hold"] is True
    assert data["notification_sent"] is True

    hold = db.session.get(LotHold, LotHold.query.filter_by(
        ncr_id=ncr_id
    ).first().hold_id)

    notification = Notification.query.filter_by(
        ncr_id=ncr_id
    ).first()

    assert hold is not None
    assert hold.active is True
    assert hold.lot_id == "LOT-T04"

    assert notification is not None
    assert notification.recipient == "Quality_Manager"
    assert "Critical NCR" in notification.message


def test_T05_repeat_ncr_detection(client):

    detected_time = (
        datetime.now(timezone.utc).replace(tzinfo=None)
        - timedelta(days=10)
    )

    # Create two NCRs for the same item
    ncr1 = NCR(
        source="incoming",
        item_id="PUMP-T05",
        lot_id="LOT-T05-001",
        quantity=1,
        severity="major",
        description="Pump leakage detected",
        detected_by="Tester",
        detected_at=detected_time
    )

    ncr2 = NCR(
        source="final",
        item_id="PUMP-T05",
        lot_id="LOT-T05-002",
        quantity=1,
        severity="major",
        description="Pump leakage detected again",
        detected_by="Tester",
        detected_at=detected_time
    )

    db.session.add_all([ncr1, ncr2])
    db.session.flush()

    # Give both NCRs the same root-cause category
    rca1 = RCA(
        ncr_id=ncr1.ncr_id,
        method="5why",
        problem_statement="Pump leakage",
        cause_chain=["Cause 1", "Cause 2", "Cause 3"],
        root_cause_category="material"
    )

    rca2 = RCA(
        ncr_id=ncr2.ncr_id,
        method="5why",
        problem_statement="Repeated pump leakage",
        cause_chain=["Cause 1", "Cause 2", "Cause 3"],
        root_cause_category="material"
    )

    db.session.add_all([rca1, rca2])
    db.session.commit()

    # Request the repeat NCR report
    response = client.get("/api/v1/ncrs/repeats")

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_repeat_ncrs"] == 2

    repeat_ids = {
        record["ncr_id"]
        for record in data["repeat_ncrs"]
    }

    assert repeat_ids == {ncr1.ncr_id, ncr2.ncr_id}

    # Verify both NCRs were flagged in the database
    saved_ncr1 = db.session.get(NCR, ncr1.ncr_id)
    saved_ncr2 = db.session.get(NCR, ncr2.ncr_id)

    assert saved_ncr1.repeat_flag is True
    assert saved_ncr2.repeat_flag is True


def test_T06_effectiveness_reminder_after_90_days(client):

    implemented_date = (
        datetime.now(timezone.utc).replace(tzinfo=None)
        - timedelta(days=90)
    )

    ncr = NCR(
        source="incoming",
        item_id="PUMP-T06",
        lot_id="LOT-T06",
        quantity=1,
        severity="major",
        description="Test effectiveness reminder",
        detected_by="Tester"
    )

    db.session.add(ncr)
    db.session.flush()

    capa = CAPA(
        ncr_id=ncr.ncr_id,
        type="corrective",
        action="Replace defective pump seal",
        owner="Quality Engineer",
        due_date=date.today(),
        status="implemented",
        implemented_at=implemented_date,
        effectiveness_check_due=date.today(),
        effectiveness_result=None
    )

    db.session.add(capa)
    db.session.commit()

    response = client.get(
        "/api/v1/capas/effectiveness/reminders"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_reminders"] == 1

    reminder = data["reminders"][0]

    assert reminder["capa_id"] == capa.capa_id
    assert reminder["ncr_id"] == ncr.ncr_id
    assert reminder["owner"] == "Quality Engineer"

    # Verify CAPA remains implemented and unchecked
    saved_capa = db.session.get(CAPA, capa.capa_id)

    assert saved_capa.status == "implemented"
    assert saved_capa.effectiveness_result is None


def test_T07_overdue_capa_escalated_to_quality_manager(client):

    ncr = NCR(
        source="incoming",
        item_id="PUMP-T07",
        lot_id="LOT-T07",
        quantity=1,
        severity="major",
        description="Test overdue CAPA",
        detected_by="Tester"
    )

    db.session.add(ncr)
    db.session.flush()

    capa = CAPA(
        ncr_id=ncr.ncr_id,
        type="corrective",
        action="Replace defective pump component",
        owner="Quality Engineer",
        due_date=date.today() - timedelta(days=5),
        status="open",
        effectiveness_check_due=date.today()
    )

    db.session.add(capa)
    db.session.commit()

    response = client.get(
        "/api/v1/capas/overdue/escalations"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_overdue_capas"] == 1
    assert data["escalated_to"] == "Quality_Manager"

    overdue = data["overdue_capas"][0]

    assert overdue["capa_id"] == capa.capa_id
    assert overdue["ncr_id"] == ncr.ncr_id
    assert overdue["status"] == "open"

    # Verify notification was created
    notification = Notification.query.filter_by(
        ncr_id=ncr.ncr_id,
        recipient="Quality_Manager"
    ).first()

    assert notification is not None
    assert "overdue" in notification.message.lower()

    # Call again to verify duplicate notifications are prevented
    second_response = client.get(
        "/api/v1/capas/overdue/escalations"
    )

    assert second_response.status_code == 200

    notifications = Notification.query.filter_by(
        ncr_id=ncr.ncr_id,
        recipient="Quality_Manager"
    ).all()

    assert len(notifications) == 1


def test_T08_transition_log_records_status_changes_in_order(client):

    # Create NCR
    ncr = NCR(
        source="incoming",
        item_id="PUMP-T08",
        lot_id="LOT-T08",
        quantity=1,
        severity="major",
        description="Test audit trail",
        detected_by="Tester",
        status="open"
    )

    db.session.add(ncr)
    db.session.commit()

    # 1. Containment: open -> contained
    response = client.post(
        f"/api/v1/ncrs/{ncr.ncr_id}/containment",
        json={
            "action": "Isolate defective pump",
            "owner": "Quality Engineer",
            "actor": "Quality_Engineer"
        }
    )

    assert response.status_code == 201

    # 2. Add RCA and approve it
    rca = RCA(
        ncr_id=ncr.ncr_id,
        method="5why",
        problem_statement="Pump leakage",
        cause_chain=[
            "Seal damaged",
            "Incorrect installation",
            "Insufficient training"
        ],
        root_cause_category="method"
    )

    db.session.add(rca)
    db.session.commit()

    response = client.post(
        f"/api/v1/ncrs/{ncr.ncr_id}/rca/approve",
        json={"approver": "Quality_Manager"}
    )

    assert response.status_code == 200

    # 3. Create CAPA
    capa = CAPA(
        ncr_id=ncr.ncr_id,
        type="corrective",
        action="Improve seal installation process",
        owner="Quality Engineer",
        due_date=date.today() + timedelta(days=10),
        status="open",
        effectiveness_check_due=date.today()
    )

    db.session.add(capa)
    db.session.commit()

    # 4. Implement CAPA
    response = client.post(
        f"/api/v1/capa/{capa.capa_id}/implement",
        json={"actor": "Quality Engineer"}
    )

    assert response.status_code == 200

    # Make effectiveness check due for testing
    capa.effectiveness_check_due = date.today()
    db.session.commit()

    # 5. Record effective result
    response = client.post(
        f"/api/v1/capa/{capa.capa_id}/effectiveness",
        json={
            "result": "effective",
            "evidence_ref": "TEST-EVIDENCE-08",
            "actor": "Quality Engineer"
        }
    )

    assert response.status_code == 200

    # Prepare NCR for closure
    ncr.status = "verifying"
    db.session.commit()

    # 6. Close NCR
    response = client.post(
        f"/api/v1/ncrs/{ncr.ncr_id}/close",
        json={"actor": "Quality_Manager"}
    )

    assert response.status_code == 200

    # Verify audit records
    logs = TransitionLog.query.order_by(
        TransitionLog.id.asc()
    ).all()

    relevant_logs = [
        log for log in logs
        if log.entity_id in {ncr.ncr_id, capa.capa_id}
    ]

    assert len(relevant_logs) == 5

    expected_transitions = [
        ("open", "contained"),
        ("contained", "contained"),
        ("open", "implemented"),
        ("implemented", "verified"),
        ("verifying", "closed")
    ]

    actual_transitions = [
        (log.from_status, log.to_status)
        for log in relevant_logs
    ]


    assert actual_transitions == expected_transitions

    # Verify each audit record has an actor and timestamp
    for log in relevant_logs:
        assert log.actor
        assert log.at is not None







