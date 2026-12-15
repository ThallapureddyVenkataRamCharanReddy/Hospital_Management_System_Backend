from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict

class InvoiceBase(BaseModel):
    patid: int
    admission_id: int
    room_id: int
    consultation_fee: Decimal = Decimal("0.00")
    room_fee: Decimal = Decimal("0.00")
    medicine_fee: Decimal = Decimal("0.00")
    totalamount: Decimal

class InvoiceCreate(InvoiceBase):
    created_at: Optional[datetime] = None

class InvoiceUpdate(BaseModel):
    patid: Optional[int] = None
    admission_id: Optional[int] = None
    room_id: Optional[int] = None
    consultation_fee: Optional[Decimal] = None
    room_fee: Optional[Decimal] = None
    medicine_fee: Optional[Decimal] = None
    totalamount: Optional[Decimal] = None

class InvoiceResponse(InvoiceBase):
    id:int
    created_at:datetime
    model_config = ConfigDict(from_attributes=True)
   


