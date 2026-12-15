
from decimal import Decimal

from sqlalchemy.orm import Mapped,mapped_column,relationship
from sqlalchemy import String,ForeignKey,Numeric, Column, Integer,DateTime,func
from app.core.database import Base
from datetime import datetime


class invoice(Base):
    __tablename__="invoice"

    id: Mapped[int]=mapped_column(Integer, primary_key=True, index=True)
    patid: Mapped[int] = mapped_column( ForeignKey("patient.patient_id"))  
    admission_id: Mapped[int] = mapped_column(ForeignKey("admission.id"))
    consultation_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    room_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    medicine_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    totalamount: Mapped[Decimal] = mapped_column(Numeric(10, 2))       
    room_id:Mapped[int]=mapped_column(ForeignKey("room.id"))
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
    