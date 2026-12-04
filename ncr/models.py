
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
