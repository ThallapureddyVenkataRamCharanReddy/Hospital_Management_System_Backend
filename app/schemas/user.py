from datetime import datetime
from pydantic import BaseModel, ConfigDict,EmailStr
from typing import Optional


class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: str
    dept: str

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str]=None
    email:  Optional[EmailStr]=None
    role:  Optional[str]=None
    dept:  Optional[str]=None
     
    
class UserResponse(UserBase):
    id:int
    
    model_config = ConfigDict(from_attributes=True)
    
    

  
