from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class PatientBase(BaseModel):
    name: str
    age: int
    phone_no: str
    assigned_dept_id: int

class PatientCreate(PatientBase):
    pass

class PatientUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    phone_no: Optional[str] = None
    assigned_dept_id: Optional[int] = None

class PatientResponse(PatientBase):
    patient_id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

