from typing import Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from decimal import Decimal

class RoomTypeBase(BaseModel):
    type_name: str
    daily_rate: Optional[int] = None
    days: Optional[int] = None
    amount: Decimal

class RoomTypeCreate(RoomTypeBase):
    pass

class RoomTypeUpdate(BaseModel):
    type_name: Optional[str] = None
    daily_rate: Optional[int] = None
    days: Optional[int] = None
    amount: Optional[Decimal] = None

class RoomTypeResponse(RoomTypeBase):
    id:int
    model_config = ConfigDict(from_attributes=True)
