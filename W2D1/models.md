## 4. CAPA (Corrective and Preventive Actions)

**Description:** Stores information about corrective and preventive actions taken to fix existing problems and prevent them from happening again.

**Attributes:** capa_id, ncr_id, type, action, owner, due_date, status, implemented_at, effectiveness_check_due, effectiveness_result, evidence_ref

## 5. TransitionLog (Audit Trail)

**Description:** Maintains an append-only record of status changes in the system. It tracks what changed, who made the change, and when it happened.

**Attributes:** id, entity, entity_id, from_status, to_status, actor, at