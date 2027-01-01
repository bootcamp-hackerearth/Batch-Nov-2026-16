from ncr.exceptions import ClosureError
from ncr.users import require_user

def verified_effective(action):
    return (action["status"] in ("verified", "closed") and action["effectiveness_result"] == "effective"
            and bool((action["evidence_ref"] or "").strip()))

def verify_closure(cursor, ncr, actor, note):
    manager = require_user(cursor, actor, "quality_manager")
    if not isinstance(note, str) or not note.strip():
        raise ClosureError("A closing note is required.", "CLOSING_NOTE_REQUIRED")
    
    ncr_id = ncr["ncr_id"]

    cursor.execute("SELECT done_at FROM containment WHERE ncr_id = %s LIMIT 1 FOR UPDATE", (ncr_id,))
    containment = cursor.fetchone()

    if not containment or not containment["done_at"]:
        raise ClosureError("Complete containment before closing the NCR.", "CONTAINMENT_REQUIRED")

    cursor.execute("""
        SELECT ncr_id FROM rca WHERE ncr_id = %s AND status = 'approved'
            AND approved_at IS NOT NULL AND approved_by IS NOT NULL FOR UPDATE
    """, (ncr_id,))

    if not cursor.fetchone():
        raise ClosureError("An approved RCA is required.", "RCA_NOT_APPROVED")

    # A missing result is different from an effective result, even after implementation.
    cursor.execute("""
        SELECT capa_id, status, effectiveness_result, evidence_ref FROM capa
        WHERE ncr_id = %s ORDER BY capa_id FOR UPDATE
    """, (ncr_id,))
    actions = cursor.fetchall()

    if not actions:
        raise ClosureError("At least one verified CAPA is required.", "CAPA_REQUIRED")
    
    for action in actions:
        if not verified_effective(action):
            raise ClosureError("Every CAPA must be verified effective with evidence.", "CAPA_UNVERIFIED")
        
    return manager, actions
