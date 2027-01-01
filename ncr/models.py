from uuid import uuid4
from sqlalchemy import (
    JSON, BigInteger, Boolean, Computed, Date, Enum, ForeignKey, Index,
    Integer, Numeric, String, Text, Uuid,
)
from sqlalchemy.orm import DeclarativeBase, mapped_column
from sqlalchemy.dialects.mysql import DATETIME

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    user_id = mapped_column(String(64), primary_key=True)
    name = mapped_column(String(100), nullable=False)
    email = mapped_column(String(255), nullable=False)
    role = mapped_column(Enum("inspector", "quality_engineer", "quality_manager",
                              "department_owner", "auditor"), nullable=False)
    is_active = mapped_column(Boolean(), nullable=False, server_default="1")

class ItemMaster(Base):
    __tablename__ = "item_master"

    item_id = mapped_column(String(20), primary_key=True)
    description = mapped_column(String(100), nullable=False)
    item_family = mapped_column(String(30), nullable=False)

class NCR(Base):
    __tablename__ = "ncr"

    ncr_id = mapped_column(Uuid(), primary_key=True, default=uuid4)
    source = mapped_column(Enum("incoming", "in_process", "final", "customer", "audit"), nullable=False)
    item_id = mapped_column(String(20), ForeignKey("item_master.item_id", ondelete="RESTRICT"), nullable=False)
    lot_id = mapped_column(Uuid(), nullable=True)
    serial_no = mapped_column(Text(), nullable=True)
    quantity = mapped_column(Numeric(12, 3), nullable=False)
    severity = mapped_column(Enum("minor", "major", "critical"), nullable=False)
    description = mapped_column(Text(), nullable=False)
    status = mapped_column(Enum("open", "contained", "investigating", "capa_open", "verifying", "closed"), nullable=False)
    repeat_flag = mapped_column(Boolean(), nullable=False)
    detected_at = mapped_column(DATETIME(fsp=6), nullable=False, index=True)
    detected_by = mapped_column(Text(), nullable=False)
    closing_note = mapped_column(Text(), nullable=True)
    closed_by = mapped_column(Text(), nullable=True)
    closed_at = mapped_column(DATETIME(fsp=6), nullable=True)

class Containment(Base):
    __tablename__ = "containment"

    containment_id = mapped_column(Integer, primary_key=True, autoincrement=True)
    ncr_id = mapped_column(Uuid(), ForeignKey("ncr.ncr_id"), nullable=False)
    action = mapped_column(Text(), nullable=False)
    owner = mapped_column(Text(), nullable=False)
    due_at = mapped_column(DATETIME(fsp=6), nullable=False)
    done_at = mapped_column(DATETIME(fsp=6), nullable=True)
    lot_hold = mapped_column(Boolean(create_constraint=True), nullable=False)

class RCA(Base):
    __tablename__ = "rca"

    ncr_id = mapped_column(Uuid(), ForeignKey("ncr.ncr_id"), primary_key=True)
    method = mapped_column(Enum("5why", "fishbone"), nullable=False)
    problem_statement = mapped_column(Text(), nullable=False)
    cause_chain = mapped_column(JSON(), nullable=False)
    root_cause_category = mapped_column(Enum("man", "machine", "material", "method", "measurement", "environment"), nullable=False)
    created_by = mapped_column(Text(), nullable=False)
    created_at = mapped_column(DATETIME(fsp=6), nullable=False)
    status = mapped_column(Enum("pending", "approved", "needs_revision"), nullable=False, server_default="pending")
    approved_by = mapped_column(Text(), nullable=True)
    approved_at = mapped_column(DATETIME(fsp=6), nullable=True)

class CAPA(Base):
    __tablename__ = "capa"
    __table_args__ = (Index("ix_capa_status_due", "status", "due_date"),)

    capa_id = mapped_column(Uuid(), primary_key=True, default=uuid4)
    ncr_id = mapped_column(Uuid(), ForeignKey("ncr.ncr_id"), nullable=False)
    type = mapped_column(Enum("corrective", "preventive"), nullable=False)
    action = mapped_column(Text(), nullable=False)
    owner = mapped_column(Text(), nullable=False)
    due_date = mapped_column(Date(), nullable=False)
    status = mapped_column(Enum("open", "in_progress", "implemented", "verified", "closed"), nullable=False, server_default="open")
    implemented_at = mapped_column(DATETIME(fsp=6), nullable=True)
    effectiveness_check_due = mapped_column(Date(), Computed("DATE(implemented_at) + INTERVAL 90 DAY"), nullable=True)
    effectiveness_result = mapped_column(Enum("effective", "not_effective"), nullable=True)
    evidence_ref = mapped_column(Text(), nullable=True)
    implementation_evidence_ref = mapped_column(Text(), nullable=True)
    verified_by = mapped_column(Text(), nullable=True)
    verified_at = mapped_column(DATETIME(fsp=6), nullable=True)

class TransitionLog(Base):
    __tablename__ = "transition_log"
    __table_args__ = (Index("ix_log_entity", "entity", "entity_id", "id"),)

    id = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    entity = mapped_column(Enum("ncr", "capa"), nullable=False)
    entity_id = mapped_column(Uuid(), nullable=False)
    from_status = mapped_column(Text(), nullable=False)
    to_status = mapped_column(Text(), nullable=False)
    actor = mapped_column(Text(), nullable=False)
    at = mapped_column(DATETIME(fsp=6), nullable=False)

class Notification(Base):
    __tablename__ = "notification"

    notification_id = mapped_column(Uuid(), primary_key=True, default=uuid4)
    ncr_id = mapped_column(Uuid(), ForeignKey("ncr.ncr_id"), nullable=False)
    capa_id = mapped_column(Uuid(), ForeignKey("capa.capa_id"), nullable=True)
    recipient_id = mapped_column(String(64), nullable=False, index=True)
    type = mapped_column(Enum("critical", "effectiveness", "overdue"), nullable=False)
    message = mapped_column(Text(), nullable=False)
    created_at = mapped_column(DATETIME(fsp=6), nullable=False)
    sent_at = mapped_column(DATETIME(fsp=6), nullable=True)
    status = mapped_column(Enum("pending", "sent", "failed"), nullable=False, server_default="pending")
    read_at = mapped_column(DATETIME(fsp=6), nullable=True)
    dedup_key = mapped_column(String(180), nullable=False, unique=True)
