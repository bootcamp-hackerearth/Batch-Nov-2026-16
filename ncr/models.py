
from sqlalchemy import (
    Column,
    Text,
    Boolean,
    DateTime,
    Numeric,
    CHAR,
    ForeignKey,
    CheckConstraint,
    Date,
    BigInteger,
    Identity
)

from sqlalchemy.orm import declarative_base
from sqlalchemy.dialects.mysql import JSON


Base = declarative_base()


# ==========================================
# 1. NCR Model
# ==========================================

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
    closing_note = Column(Text, nullable=True)


# ==========================================
# 2. Containment Model
# ==========================================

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


# ==========================================
# 3. RCA Model
# ==========================================

class RCA(Base):
    __tablename__ = "rca"

    __table_args__ = (
        CheckConstraint(
            "method IN ('5why', 'fishbone')",
            name="check_rca_method"
        ),
        CheckConstraint(
            "root_cause_category IN ('man', 'machine', 'material', 'method', 'measurement', 'environment')",
            name="check_rca_category"
        ),
    )

    ncr_id = Column(
        CHAR(36),
        ForeignKey("ncr.ncr_id"),
        primary_key=True
    )

    method = Column(Text, nullable=False)
    problem_statement = Column(Text, nullable=False)
    cause_chain = Column(JSON, nullable=False)
    root_cause_category = Column(Text, nullable=False)
    approved_by = Column(Text, nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)


# ==========================================
# 4. CAPA Model
# ==========================================

class CAPA(Base):
    __tablename__ = "capa"

    __table_args__ = (
        CheckConstraint(
            "type IN ('corrective', 'preventive')",
            name="check_capa_type"
        ),
        CheckConstraint(
            "status IN ('open', 'in_progress', 'implemented', 'verified', 'closed')",
            name="check_capa_status"
        ),
        CheckConstraint(
            "effectiveness_result IN ('effective', 'not_effective')",
            name="check_capa_effectiveness"
        ),
    )

    capa_id = Column(CHAR(36), primary_key=True)

    ncr_id = Column(
        CHAR(36),
        ForeignKey("ncr.ncr_id"),
        nullable=False
    )

    type = Column(Text, nullable=False)
    action = Column(Text, nullable=False)
    owner = Column(Text, nullable=False)
    due_date = Column(Date, nullable=False)
    status = Column(Text, nullable=False)
    implemented_at = Column(DateTime(timezone=True), nullable=True)
    effectiveness_check_due = Column(Date, nullable=True)
    effectiveness_result = Column(Text, nullable=True)
    evidence_ref = Column(Text, nullable=True)


# ==========================================
# 5. TransitionLog Model
# ==========================================

class TransitionLog(Base):
    __tablename__ = "transition_log"

    __table_args__ = (
        CheckConstraint(
            "entity IN ('ncr', 'capa')",
            name="check_transition_entity"
        ),
    )

    id = Column(
        BigInteger,
        Identity(start=1),
        primary_key=True
    )

    entity = Column(Text, nullable=False)
    entity_id = Column(CHAR(36), nullable=False)
    from_status = Column(Text, nullable=False)
    to_status = Column(Text, nullable=False)
    actor = Column(Text, nullable=False)
    at = Column(DateTime(timezone=True), nullable=False)

# ==========================================
# 6. User Model
# ==========================================


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('inspector', 'quality_engineer', 'quality_manager', "
            "'department_owner', 'auditor')",
            name="check_user_role"
        ),
    )

    user_id = Column(CHAR(36), primary_key=True)
    name = Column(Text, nullable=False)
    role = Column(Text, nullable=False)
