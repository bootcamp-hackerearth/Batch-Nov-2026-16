from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    DateTime,
    Numeric,
    CHAR,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


# NCR Model
class NCR(Base):
    __tablename__ = "ncr"

    __table_args__ = (
        CheckConstraint(
            "source IN ('incoming', 'in_process', 'final', 'customer', 'audit')",
            name="check_ncr_source"
        ),
        CheckConstraint(
            "severity IN ('minor', 'major', 'critical')",
            name="check_ncr_severity"
        ),
        CheckConstraint(
            "status IN ('open', 'contained', 'investigating', 'capa_open', 'verifying', 'closed')",
            name="check_ncr_status"
        ),
    )

    ncr_id = Column(CHAR(36), primary_key=True)
    source = Column(Text, nullable=False)
    item_id = Column(Text, nullable=False)
    lot_id = Column(CHAR(36), nullable=True)
    serial_no = Column(Text, nullable=True)
    quantity = Column(Numeric(12, 3), nullable=False)
    severity = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Text, nullable=False)
    repeat_flag = Column(Boolean, nullable=False)
    detected_at = Column(DateTime(timezone=True), nullable=False)
    detected_by = Column(Text, nullable=False)


# Containment Model
class Containment(Base):
    __tablename__ = "containment"

    ncr_id = Column(
        CHAR(36),
        ForeignKey("ncr.ncr_id"),
        primary_key=True
    )

    action = Column(Text, nullable=False)
    owner = Column(Text, nullable=False)
    done_at = Column(DateTime(timezone=True), nullable=True)
    lot_hold = Column(Boolean, nullable=False)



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