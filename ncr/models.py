
class NCR:
    def __init__(
        self, ncr_id, source, item_id, lot_id,
        serial_no, quantity, severity, description,
        status, repeat_flag, detected_at, detected_by
    ):
        self.ncr_id = ncr_id
        self.source = source
        self.item_id = item_id
        self.lot_id = lot_id
        self.serial_no = serial_no
        self.quantity = quantity
        self.severity = severity
        self.description = description
        self.status = status
        self.repeat_flag = repeat_flag
        self.detected_at = detected_at
        self.detected_by = detected_by


class Containment:
    def __init__(self, ncr_id, action, owner, done_at, lot_hold):
        self.ncr_id = ncr_id
        self.action = action
        self.owner = owner
        self.done_at = done_at
        self.lot_hold = lot_hold


class RCA:
    def __init__(
        self,
        ncr_id,
        method,
        problem_statement,
        cause_chain,
        root_cause_category,
        approved_by,
        approved_at
    ):
        self.ncr_id = ncr_id
        self.method = method
        self.problem_statement = problem_statement
        self.cause_chain = cause_chain
        self.root_cause_category = root_cause_category
        self.approved_by = approved_by
        self.approved_at = approved_at

class CAPA:
    def __init__(
        self,
        capa_id,
        ncr_id,
        type,
        action,
        owner,
        due_date,
        status,
        implemented_at,
        effectiveness_check_due,
        effectiveness_result,
        evidence_ref
    ):
        self.capa_id = capa_id
        self.ncr_id = ncr_id
        self.type = type
        self.action = action
        self.owner = owner
        self.due_date = due_date
        self.status = status
        self.implemented_at = implemented_at
        self.effectiveness_check_due = effectiveness_check_due
        self.effectiveness_result = effectiveness_result
        self.evidence_ref = evidence_ref   

        
             
class TransitionLog:
    def __init__(
        self,
        id,
        entity,
        entity_id,
        from_status,
        to_status,
        actor,
        at
    ):
        self.id = id
        self.entity = entity
        self.entity_id = entity_id
        self.from_status = from_status
        self.to_status = to_status
        self.actor = actor
        self.at = at