from typing import Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class PrescriptionBase(BaseModel):
    admission_id: int
    medicine_id: int
    quantity: int = 1
    prescribed_doc_id: int
    description: str

class PrescriptionCreate(PrescriptionBase):
    issued_at: Optional[datetime] = None

class PrescriptionUpdate(BaseModel):
    admission_id: Optional[int] = None
    medicine_id: Optional[int] = None
    quantity: Optional[int] = None
    prescribed_doc_id: Optional[int] = None
    description: Optional[str] = None

class PrescriptionResponse(PrescriptionBase):
    id:int
    prescribed_doc_id:int
    description:str
    model_config = ConfigDict(from_attributes=True)






