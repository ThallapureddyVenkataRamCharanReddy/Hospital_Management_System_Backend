from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional


class AdmissionBase(BaseModel):
    patient_id:int
    assigned_dept_id:int
    assigned_receptionist_id:int
    roomid:int


class AdmissionCreate(AdmissionBase):
    datetime_joined:Optional[datetime]=None
    datetime_leaved:Optional[datetime]=None


class AdmissionUpdate(BaseModel):
    patient_id:Optional[int]=None
    assigned_dept_id:Optional[int]=None
    assigned_receptionist_id:Optional[int]=None
    roomid: Optional[int]=None
    datetime_joined:Optional[datetime]=None
    datetime_leaved:Optional[datetime]=None


class AdmissionResponse(AdmissionBase):
    id:int
    datetime_joined:datetime
    datetime_leaved:Optional[datetime]=None
    model_config = ConfigDict(from_attributes=True)
    
    

  
