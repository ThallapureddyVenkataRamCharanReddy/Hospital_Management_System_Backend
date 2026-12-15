from typing import Optional
from pydantic import BaseModel, ConfigDict
from decimal import Decimal

class MedicineBase(BaseModel):
    medicine_name:str
    stock_quantity:int
    total_amount:Decimal


class MedicineCreate(MedicineBase):
    pass


class MedicineUpdate(BaseModel):
    medicine_name:Optional[str]=None
    stock_quantity:Optional[int]=None
    total_amount:Optional[Decimal]=None

class MedicineResponse(MedicineBase):
    id:int
    total_amount:Decimal
    model_config = ConfigDict(from_attributes=True)


