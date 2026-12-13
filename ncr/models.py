from uuid import uuid4
from sqlalchemy import (
    JSON, BigInteger, Boolean, CheckConstraint, Computed, Date, Enum, ForeignKey,
    Integer, Numeric, Text, Uuid, text,
)
from sqlalchemy.orm import DeclarativeBase, mapped_column
from sqlalchemy.dialects.mysql import DATETIME

USERS = {
    "INS001": "inspector",
    "QE001": "quality_engineer",
    "QE002": "quality_engineer",
    "QM001": "quality_manager",
    "DO001": "department_owner",
    "AUD001": "auditor",
}

class Base(DeclarativeBase):
    pass

class NCR(Base):
    __tablename__ = "ncr"

    ncr_id = mapped_column(Uuid(),primary_key=True,default=uuid4,nullable=False)
    source = mapped_column(Enum("incoming","in_process","final","customer","audit"),nullable=False)
    item_id = mapped_column(Text(),nullable=False)
    lot_id = mapped_column(Uuid(),nullable=True)
    serial_no = mapped_column(Text(),nullable=True)
    quantity = mapped_column(Numeric(12, 3), nullable=False)
    severity = mapped_column(Enum("minor","major","critical"),nullable=False)
    description = mapped_column(Text(),nullable=False)
    status = mapped_column(Enum("open","contained","investigating","capa_open","verifying","closed"),nullable=False)
    repeat_flag = mapped_column(Boolean(),nullable=False)
    detected_at = mapped_column(DATETIME(fsp=6),nullable=False)
    detected_by = mapped_column(Text(),nullable=False)

class Containment(Base):
    __tablename__ = "containment"

    containment_id = mapped_column(Integer, primary_key=True, autoincrement=True)
    ncr_id = mapped_column(Uuid(), ForeignKey("ncr.ncr_id"), nullable=False)
    action = mapped_column(Text(), nullable=False)
    owner = mapped_column(Text(), nullable=False)
    done_at = mapped_column(DATETIME(fsp=6), nullable=True)
    lot_hold = mapped_column(Boolean(create_constraint=True), nullable=False)

class RCA(Base):
    __tablename__ = "rca"

    ncr_id = mapped_column(Uuid(), ForeignKey("ncr.ncr_id"), primary_key=True)
    method = mapped_column(Enum("5why", "fishbone"), nullable=False)
    problem_statement = mapped_column(Text(), nullable=False)
    cause_chain = mapped_column(JSON(), nullable=False)
    root_cause_category = mapped_column(Enum("man", "machine", "material", "method", "measurement", "environment"),nullable=False)
    approved_by = mapped_column(Text(), nullable=True)
    approved_at = mapped_column(DATETIME(fsp=6), nullable=True)

class CAPA(Base):
    __tablename__ = "capa"

    capa_id = mapped_column(Uuid(), primary_key=True, default=uuid4)
    ncr_id = mapped_column(Uuid(), ForeignKey("ncr.ncr_id"), nullable=False)
    type = mapped_column(Enum("corrective", "preventive"), nullable=False)
    action = mapped_column(Text(), nullable=False)
    owner = mapped_column(Text(), nullable=False)
    due_date = mapped_column(Date(), nullable=False)
    status = mapped_column(Enum("open", "in_progress", "implemented", "verified", "closed"),nullable=False,server_default="open")
    implemented_at = mapped_column(DATETIME(fsp=6), nullable=True)
    effectiveness_check_due = mapped_column(Date(), Computed("DATE(implemented_at) + INTERVAL 90 DAY"), nullable=True)
    effectiveness_result = mapped_column(Enum("effective", "not_effective"), nullable=True)
    evidence_ref = mapped_column(Text(), nullable=True)

class TransitionLog(Base):
    __tablename__ = "transition_log"

    id = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    entity = mapped_column(Enum("ncr", "capa"), nullable=False)
    entity_id = mapped_column(Uuid(), nullable=False)
    from_status = mapped_column(Text(), nullable=False)
    to_status = mapped_column(Text(), nullable=False)
    actor = mapped_column(Text(), nullable=False)
    at = mapped_column(DATETIME(fsp=6), nullable=False)