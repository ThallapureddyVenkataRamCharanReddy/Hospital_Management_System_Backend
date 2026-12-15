from typing import Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class StaffAttendenceBase(BaseModel):
    userid: int
    login_at: Optional[datetime] = None
    logout_at: Optional[datetime] = None


class StaffAttendenceCreate(StaffAttendenceBase):
    pass

class StaffAttendenceUpdate(BaseModel):
    userid: Optional[int] = None
    login_at: Optional[datetime] = None
    logout_at: Optional[datetime] = None

class StaffAttendenceResponse(StaffAttendenceBase):
    id: int
    
    model_config = ConfigDict(from_attributes=True)