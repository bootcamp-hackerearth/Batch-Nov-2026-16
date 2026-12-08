"""Application workflows for the NCR and CAPA management system."""
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from uuid import UUID
from ncr.audit.log import AuditLog
from ncr.capa.capa import create_capa, escalate_overdue_capa, mark_implemented
from ncr.capa.effectiveness import create_effectiveness_reminder, verify_capa
from ncr.containment.containment import (
    add_containment,
    containment_deadline,
    generate_containment_reminder,
    generate_overdue_containment_report,
    is_containment_late,
)
from ncr.exceptions import ConflictError, DomainError, PersistenceError, RecordNotFoundError, ValidationError
from ncr.intake.ncr import containment_alerts, raise_ncr
from ncr.lifecycle.transitions import close_ncr, transition_ncr
from ncr.models import (
    CAPA, NCR, RCA, CapaStatus, CapaType, Containment, EffectivenessResult,
    Method, Role, RootCauseCategory, Severity, Source, Status,
)
from ncr.rca.rca import add_rca
from ncr.repeats.detect import detect_repeats, systemic_review_list
from ncr.storage import (
    OperationAuditLog,
    load_capas,
    load_containments,
    load_ncrs,
    load_rcas,
    load_workspace,
    save_workspace,
)

MIN_ID_LENGTH = 4

# APPLICATION STATE
@dataclass
class ApplicationState:
    ncrs: list[NCR] = field(default_factory=list)
    containments: list[Containment] = field(default_factory=list)
    rcas: list[RCA] = field(default_factory=list)
    capas: list[CAPA] = field(default_factory=list)
    audit_log: OperationAuditLog = field(default_factory=OperationAuditLog)

    @classmethod
    def load(cls) -> "ApplicationState":
        """Load the records and audit history for one CLI operation.
        If the combined workspace does not exist yet, read the older separate files.
        """
        workspace = load_workspace()
        try:
            return cls(
                ncrs=load_ncrs(workspace["ncrs"]),
                containments=load_containments(workspace["containments"]),
                rcas=load_rcas(workspace["rcas"]),
                capas=load_capas(workspace["capas"]),
                audit_log=OperationAuditLog(AuditLog.deserialize_entries(workspace["audit"])),
            )
        except (ValueError, InvalidOperation, KeyError, TypeError, ValidationError) as error:
            raise PersistenceError(f"Could not load a saved record. {error}") from error

    def save(self) -> None:
        """Save all records and the audit history for the current operation.
        Both are written in one workspace update.
        """
        save_workspace(self.ncrs, self.containments, self.rcas, self.capas, self.audit_log)

# RECORD LOOKUP HELPERS
def find_id(prefix: str, ids: list[UUID], label: str) -> UUID:
    """Find a record using its full UUID or the first few characters.
    The prefix needs at least four characters and must identify exactly one record.
    """
    value = prefix.strip().lower()
    if len(value) < MIN_ID_LENGTH:
        raise ValidationError(
            f"Enter at least the first {MIN_ID_LENGTH} characters "
            f"of the {label} id."
        )
    matches = [item for item in ids if str(item).startswith(value)]
    if not matches:
        raise RecordNotFoundError(f"{label} {prefix} not found.")
    if len(matches) > 1:
        raise ConflictError(
            f"{label} id {prefix} matches more than one record. "
            "Enter more characters."
        )
    return matches[0]

def get_ncr(state: ApplicationState, ncr_id: str) -> NCR:
    """Look up an NCR in the current records.
    The ID can be a full UUID or a unique prefix.
    """
    found = find_id(
        ncr_id,
        [ncr.ncr_id for ncr in state.ncrs],
        "NCR",
    )
    return next(ncr for ncr in state.ncrs if ncr.ncr_id == found)

def get_capa(state: ApplicationState, capa_id: str) -> CAPA:
    """Look up a CAPA in the current records.
    The ID can be a full UUID or a unique prefix.
    """
    found = find_id(
        capa_id,
        [capa.capa_id for capa in state.capas],
        "CAPA",
    )
    return next(capa for capa in state.capas if capa.capa_id == found)

def get_containment(
    state: ApplicationState,
    ncr_id: UUID,
) -> Containment | None:
    """Find the containment record linked to an NCR.
    Return None if containment has not been recorded.
    """
    return next(
        (
            item
            for item in state.containments
            if item.ncr_id == ncr_id
        ),
        None,
    )

def get_rca(state: ApplicationState, ncr_id: UUID) -> RCA | None:
    """Find the saved RCA for an NCR.
    Return None if no RCA has been recorded.
    """
    return next(
        (rca for rca in state.rcas if rca.ncr_id == ncr_id),
        None,
    )

def get_ncr_capas(state: ApplicationState, ncr_id: UUID) -> list[CAPA]:
    """Collect all corrective and preventive actions linked to an NCR.
    Include actions at every status so closure can check the complete list.
    """
    return [
        capa
        for capa in state.capas
        if capa.ncr_id == ncr_id
    ]

# DISPLAY HELPERS
def print_ncr(ncr: NCR) -> None:
    """Print an NCR's details, including its status, affected item, and repeat flag.
    Show the detection details so a reader can identify the report.
    """
    print(f"\nNCR ID: {ncr.ncr_id}")
    print(f"Item ID: {ncr.item_id}")
    print(f"Source: {ncr.source.value}")
    print(f"Severity: {ncr.severity.value}")
    print(f"Status: {ncr.status.value}")
    print(f"Quantity: {ncr.quantity}")
    print(f"Lot ID: {ncr.lot_id}")
    print(f"Serial number: {ncr.serial_no}")
    print(f"Description: {ncr.description}")
    print(f"Detected by: {ncr.detected_by}")
    print(f"Detected at: {ncr.detected_at}")
    print(f"Repeat flag: {ncr.repeat_flag}")

def print_capa(capa: CAPA) -> None:
    """Print the CAPA's owner, status, and due dates.
    Show the effectiveness deadline once the action has been implemented.
    """
    print(f"\nCAPA ID: {capa.capa_id}")
    print(f"NCR ID: {capa.ncr_id}")
    print(f"Type: {capa.type.value}")
    print(f"Action: {capa.action}")
    print(f"Owner: {capa.owner}")
    print(f"Due date: {capa.due_date}")
    print(f"Status: {capa.status.value}")
    print(f"Implemented at: {capa.implemented_at}")
    if capa.status in (CapaStatus.OPEN, CapaStatus.IN_PROGRESS) or capa.implemented_at is None:
        print("Effectiveness check due: after implementation")
    else:
        print(f"Effectiveness check due: {capa.effectiveness_check_due}")
    result = capa.effectiveness_result
    print(f"Effectiveness result: {result.value if result else None}")
    print(f"Evidence: {capa.evidence_ref}")

def print_containment(containment: Containment) -> None:
    """Show the action, owner, completion time, and hold flag for a containment record.
    Use the same details on the save confirmation and containment list.
    """
    print(f"NCR ID: {containment.ncr_id}")
    print(f"Action: {containment.action}")
    print(f"Owner: {containment.owner}")
    print(f"Completed at: {containment.done_at}")
    print(f"Material on hold: {'Yes' if containment.lot_hold else 'No'}")

# NCR OPERATIONS
def handle_ncr_create(
    state: ApplicationState,
    source: str,
    item_id: str,
    lot_id: UUID | None,
    serial_no: str | None,
    quantity: Decimal,
    description: str,
    severity: str,
    detected_by: str,
) -> None:
    """Create and save an NCR using the information entered at intake.
    Show the confirmation and any critical alert returned by the core.
    """
    ncr, notifications = raise_ncr(
        source=Source(source),
        item_id=item_id,
        lot_id=lot_id,
        serial_no=serial_no,
        quantity=quantity,
        description=description,
        severity=Severity(severity),
        detected_by=detected_by,
    )

    state.ncrs.append(ncr)
    state.save()

    for notification in notifications:
        print(f"\n{notification}")

def handle_ncr_list(state: ApplicationState) -> None:
    """Print a short list of all saved NCRs with their severity and status.
    Show an empty-list message when there are no records.
    """
    if not state.ncrs:
        print("No NCR records found.")
        return

    print("\nNCR ID | Item | Severity | Status")

    for ncr in state.ncrs:
        print(
            f"{ncr.ncr_id} | {ncr.item_id} | "
            f"{ncr.severity.value} | {ncr.status.value}"
        )

def handle_ncr_show(state: ApplicationState, ncr_id: str) -> None:
    """Display the selected NCR and its linked containment, RCA, and CAPAs.
    Include the containment deadline and show whether the recorded action was late.
    """
    ncr = get_ncr(state, ncr_id)
    print_ncr(ncr)

    print(f"Containment deadline: {containment_deadline(ncr)}")

    containment = get_containment(state, ncr.ncr_id)

    if containment is None:
        print("Containment: not recorded")
    else:
        hold = "yes" if containment.lot_hold else "no"
        print(
            f"Containment: {containment.action} "
            f"(owner {containment.owner}, done at {containment.done_at}, "
            f"material on hold {hold})"
        )
        print(
            f"Containment late: "
            f"{is_containment_late(ncr, containment)}"
        )

    rca = get_rca(state, ncr.ncr_id)

    if rca is None:
        print("RCA: not recorded")
    else:
        print(
            f"RCA: {rca.method.value}, "
            f"category {rca.root_cause_category.value}, "
            f"approved by {rca.approved_by}"
        )

    capas = get_ncr_capas(state, ncr.ncr_id)
    print(f"CAPAs: {len(capas)}")

    for capa in capas:
        print(
            f"  {capa.capa_id} | "
            f"{capa.type.value} | {capa.status.value}"
        )

# CONTAINMENT OPERATIONS
def handle_quality_alerts(state: ApplicationState) -> None:
    """Show open critical NCRs in the Quality Manager's queue.
    Print an empty-queue message when none are waiting for containment.
    """
    alerts = containment_alerts(state.ncrs, Role.QUALITY_MANAGER)
    for alert in alerts:
        print(alert)
    if not alerts:
        print("No critical NCRs awaiting containment.")


def handle_containment_add(
    state: ApplicationState,
    ncr_id: str,
    action: str,
    owner: str,
    done_now: bool,
    lot_hold: bool,
    actor: str | None,
) -> None:
    """Create or replace the containment record for an open NCR.
    If the action is marked complete, move the NCR to contained and save the record and status
    together.
    """
    ncr = get_ncr(state, ncr_id)

    done_at = datetime.now(timezone.utc) if done_now else None

    containment = add_containment(
        ncr=ncr,
        action=action,
        owner=owner,
        done_at=done_at,
        lot_hold=lot_hold,
    )

    existing = get_containment(state, ncr.ncr_id)

    if existing is not None:
        state.containments.remove(existing)

    state.containments.append(containment)
    if containment.done_at is not None:
        transition_ncr(
            ncr=ncr,
            target=Status.CONTAINED,
            actor=actor or "",
            audit_log=state.audit_log,
            containment=containment,
        )

    state.save()
    print("\nCONTAINMENT SAVED")
    print_containment(containment)
    if containment.done_at is not None:
        print(f"\nNCR status updated to: {ncr.status.value}")


def handle_containment_list(state: ApplicationState) -> None:
    """Show each recorded containment action with its owner, completion time, and hold status.
    Pending actions have no completion time.
    """
    if not state.containments:
        print("No containment records found.")
        return

    for containment in state.containments:
        print()
        print_containment(containment)


def handle_containment_reminder(state: ApplicationState, ncr_id: str) -> None:
    """Show the containment reminder for one NCR.
    Show the deadline if containment has yet to be recorded.
    """
    ncr = get_ncr(state, ncr_id)
    containment = get_containment(state, ncr.ncr_id)

    if containment is None:
        print(f"No containment recorded. Deadline: {containment_deadline(ncr)}")
        return

    reminder = generate_containment_reminder(ncr, containment)

    if reminder:
        print(reminder)
    else:
        print("Containment is already completed.")

# INVESTIGATION AND RCA OPERATIONS
def handle_investigation_start(state: ApplicationState, ncr_id: str, actor: str) -> None:
    """Move a contained NCR into investigation.
    Save the new status with its audit entry.
    """
    ncr = get_ncr(state, ncr_id)

    transition_ncr(
        ncr=ncr,
        target=Status.INVESTIGATING,
        actor=actor,
        audit_log=state.audit_log,
    )

    state.save()
    print(f"NCR {ncr.ncr_id} moved to investigating.")

def handle_investigation_add_rca(
    state: ApplicationState,
    ncr_id: str,
    method: str,
    problem_statement: str,
    cause_chain: list[str],
    category: str,
    approved_by: str,
    approver_role: str,
) -> None:
    """Save an RCA approved for an NCR under investigation.
    Replace any older RCA for that NCR and check whether the new root cause matches earlier
    reports.
    """
    ncr = get_ncr(state, ncr_id)

    rca = add_rca(
        ncr=ncr,
        method=Method(method),
        problem_statement=problem_statement,
        cause_chain=cause_chain,
        root_cause_category=RootCauseCategory(category),
        approved_by=approved_by,
        approver_role=Role(approver_role),
    )

    existing = get_rca(state, ncr.ncr_id)

    if existing is not None:
        state.rcas.remove(existing)

    state.rcas.append(rca)

    categories = {
        item.ncr_id: item.root_cause_category
        for item in state.rcas
    }

    ncr_records = [
        (record, categories.get(record.ncr_id))
        for record in state.ncrs
        if record.ncr_id != ncr.ncr_id
    ]

    repeats = detect_repeats(
        new_ncr=ncr,
        category=rca.root_cause_category,
        ncr_records=ncr_records,
        audit_log=state.audit_log,
    )

    state.save()

    print("\nRCA CREATED AND APPROVED")
    print(f"NCR ID: {rca.ncr_id}")
    print(f"Method: {rca.method.value}")
    print(f"Category: {rca.root_cause_category.value}")
    print(f"Approved by: {rca.approved_by}")

    if repeats:
        print("\nREPEAT NCR DETECTED")

        for repeat in repeats:
            print(repeat.ncr_id)

# CAPA OPERATIONS
def handle_capa_create(
    state: ApplicationState,
    ncr_id: str,
    capa_type: str,
    action: str,
    owner: str,
    due_date: date,
    actor: str,
) -> None:
    """Create a CAPA under the selected NCR's approved RCA.
    If the NCR is still investigating, move it to CAPA open and save the action with that status
    change.
    """
    ncr = get_ncr(state, ncr_id)
    rca = get_rca(state, ncr.ncr_id)

    if rca is None:
        raise RecordNotFoundError("No RCA found for this NCR.")

    # create_capa receives the RCA. Check the parent NCR's stage here.
    if ncr.status not in (Status.INVESTIGATING, Status.CAPA_OPEN):
        raise DomainError(
            "CAPA creation requires an NCR in investigating "
            "or capa_open status."
        )

    capa = create_capa(
        rca=rca,
        capa_type=CapaType(capa_type),
        action=action,
        owner=owner,
        due_date=due_date,
    )

    if ncr.status == Status.INVESTIGATING:
        transition_ncr(
            ncr=ncr,
            target=Status.CAPA_OPEN,
            rca=rca,
            capa=capa,
            actor=actor,
            audit_log=state.audit_log,
        )

    state.capas.append(capa)
    state.save()

    print("\nCAPA CREATED")
    print_capa(capa)
    print(f"\nNCR status: {ncr.status.value}")

def handle_capa_list(state: ApplicationState) -> None:
    """Print every CAPA in the workspace.
    Show an empty-list message when no actions have been created.
    """
    if not state.capas:
        print("No CAPA records found.")
        return

    for capa in state.capas:
        print_capa(capa)

def handle_capa_implement(
    state: ApplicationState,
    capa_id: str,
    actor: str,
    implemented_at: datetime | None,
) -> None:
    """Record the CAPA implementation time and recalculate its effectiveness check date.
    The core checks whether a reopened NCR has a fresh RCA before it can move to CAPA open.
    """
    capa = get_capa(state, capa_id)
    ncr = get_ncr(state, str(capa.ncr_id))

    updated = mark_implemented(
        capa=capa,
        implemented_at=implemented_at or datetime.now(timezone.utc),
        actor=actor,
        audit_log=state.audit_log,
        ncr=ncr,
        rca=get_rca(state, ncr.ncr_id),
    )
    state.capas[state.capas.index(capa)] = updated
    state.save()

    print("\nCAPA MARKED AS IMPLEMENTED")
    print_capa(updated)

def handle_capa_escalate(state: ApplicationState, capa_id: str) -> None:
    """Show whether a selected CAPA needs escalation.
    Only open actions past their due date generate an escalation message.
    """
    capa = get_capa(state, capa_id)
    message = escalate_overdue_capa(capa)

    if message:
        print(message)
    else:
        print("This CAPA does not currently require escalation.")

# EFFECTIVENESS OPERATIONS
def handle_effectiveness_verify(
    state: ApplicationState,
    capa_id: str,
    result: str,
    evidence: str,
    actor: str,
) -> None:
    """Record the result and evidence for a CAPA and save the related NCR and audit entries.
    An ineffective result sends the action back for rework and the NCR back to investigation.
    """
    capa = get_capa(state, capa_id)
    ncr = get_ncr(state, str(capa.ncr_id))

    updated = verify_capa(
        ncr=ncr,
        capa=capa,
        result=EffectivenessResult(result),
        evidence_ref=evidence,
        actor=actor,
        audit_log=state.audit_log,
    )

    state.capas[state.capas.index(capa)] = updated

    state.save()

    print("\nEFFECTIVENESS RESULT RECORDED")
    print_capa(updated)

    if updated.effectiveness_result == EffectivenessResult.NOT_EFFECTIVE:
        print("\nNCR REOPENED FOR INVESTIGATION.")

# NCR CLOSURE
def handle_lifecycle_close(
    state: ApplicationState,
    ncr_id: str,
    closing_note: str,
    actor_role: str,
    actor: str,
) -> None:
    """Gather the selected NCR's containment, RCA, and full CAPA list for the closure checks.
    On success, save the closed status and the manager's note.
    """
    ncr = get_ncr(state, ncr_id)

    containment = get_containment(state, ncr.ncr_id)
    rca = get_rca(state, ncr.ncr_id)
    capas = get_ncr_capas(state, ncr.ncr_id)

    close_ncr(
        ncr=ncr,
        containment=containment,
        rca=rca,
        capas=capas,
        closing_note=closing_note,
        actor_role=Role(actor_role),
        actor=actor,
        audit_log=state.audit_log,
    )

    state.save()
    print(f"NCR {ncr.ncr_id} successfully closed.")

# REPORTS AND REMINDERS
def handle_overdue_containment(state: ApplicationState) -> None:
    """Show NCRs with missing or unfinished containment after their deadline.
    Include the owner and action when a containment record exists.
    """
    records = generate_overdue_containment_report(
        ncrs=state.ncrs,
        containments=state.containments,
    )

    if not records:
        print("No overdue containment records.")
        return

    print("\nOVERDUE CONTAINMENT REPORT")

    for ncr, containment, deadline in records:
        print(f"\nNCR ID: {ncr.ncr_id}")
        print(f"Item ID: {ncr.item_id}")
        print(f"Severity: {ncr.severity.value}")
        print(f"Deadline: {deadline}")

        if containment is None:
            print("Containment: Not created")
        else:
            print(f"Owner: {containment.owner}")
            print(f"Action: {containment.action}")

def handle_repeat_report(state: ApplicationState) -> None:
    """Print NCRs marked as repeats in the systemic review report.
    Show the oldest detected issue first.
    """
    records = systemic_review_list(state.ncrs)

    if not records:
        print("No repeat NCRs found.")
        return

    print("\nSYSTEMIC REVIEW REPORT")

    for ncr in records:
        print(
            f"{ncr.ncr_id} | {ncr.item_id} | "
            f"{ncr.detected_at} | {ncr.status.value}"
        )

def handle_reminders(state: ApplicationState) -> None:
    """Show reminders for pending containment and due effectiveness checks.
    Also show escalations for overdue open CAPAs.
    """
    messages = []
    for ncr in state.ncrs:
        containment = get_containment(state, ncr.ncr_id)

        if containment is not None:
            reminder = generate_containment_reminder(ncr, containment)

            if reminder:
                messages.append(reminder)

    for capa in state.capas:
        effectiveness_reminder = create_effectiveness_reminder(capa)

        if effectiveness_reminder:
            messages.append(effectiveness_reminder)

        escalation = escalate_overdue_capa(capa)

        if escalation:
            messages.append(escalation)

    if messages:
        print("\n\n".join(messages))
    else:
        print("No reminders or escalations.")

# AUDIT LOG
def handle_audit_view(state: ApplicationState, entity: str | None) -> None:
    """Print status changes, with an optional filter for NCRs or CAPAs.
    Include closing notes and verification evidence where available.
    """
    entries = state.audit_log.entries()

    if entity:
        entries = [
            entry
            for entry in entries
            if entry.entity.value == entity
        ]

    if not entries:
        print("No audit entries found.")
        return

    print("\nAUDIT LOG")

    for entry in entries:
        print(
            f"#{entry.id} {entry.entity.value} {entry.entity_id} | "
            f"{entry.from_status} -> {entry.to_status} | "
            f"{entry.actor} | {entry.at}"
        )
        if entry.closing_note:
            print(f"  Closing note: {entry.closing_note}")
        if entry.effectiveness_result:
            print(f"  Effectiveness: {entry.effectiveness_result} | Evidence: {entry.evidence_ref}")

# OPERATION EXECUTION
def run_operation(handler, **values: object) -> None:
    """Load the saved workspace and call the selected application function with the supplied
    inputs.
    Turn common data and save errors into messages for the CLI.
    """
    try:
        state = ApplicationState.load()
        handler(state, **values)

    except (DomainError, ValueError, InvalidOperation) as error:
        print(f"\nError: {error}")
