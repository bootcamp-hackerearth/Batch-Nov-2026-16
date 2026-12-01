from sqlalchemy.dialects.postgresql import JSONB
import uuid
from datetime import date,datetime, timezone

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# Base class for all database models
class Base(DeclarativeBase):
    pass


# F-01: Non-Conformance Report
class NCR(Base):
    __tablename__ = "ncr"

    ncr_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    source: Mapped[str] = mapped_column(String(50), nullable=False)
    item_id: Mapped[str] = mapped_column(String(100), nullable=False)

    lot_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        nullable=True
    )

    serial_no: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="open"
    )

    repeat_flag: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    detected_by: Mapped[str] = mapped_column(String(100), nullable=False)


# F-02: Containment
class Containment(Base):
    __tablename__ = "containment"

    ncr_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ncr.ncr_id"),
        primary_key=True
    )

    action: Mapped[str] = mapped_column(Text, nullable=False)
    owner: Mapped[str] = mapped_column(String(100), nullable=False)

    done_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    lot_hold: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

  
# F-03: Root Cause Analysis
class RCA(Base):
    __tablename__ = "rca"

    ncr_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ncr.ncr_id"),
        primary_key=True
    )

    method: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    problem_statement: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    cause_chain: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False
    )

    root_cause_category: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    approved_by: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    approved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )


# F-04 and F-05: Corrective and Preventive Actions
class CAPA(Base):
    __tablename__ = "capa"

    capa_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    ncr_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ncr.ncr_id"),
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    action: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    owner: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    due_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    implemented_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    effectiveness_check_due: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    effectiveness_result: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    evidence_ref: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )


# F-08: Audit Trail / Transition Log
class TransitionLog(Base):
    __tablename__ = "transition_log"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    entity: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    entity_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False
    )

    from_status: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    to_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    actor: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

  
