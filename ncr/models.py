from uuid import uuid4
from sqlalchemy import Uuid, Enum, Text, Numeric, Boolean, Integer, ForeignKey
from sqlalchemy.orm import DeclarativeBase, mapped_column
from sqlalchemy.dialects.mysql import DATETIME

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