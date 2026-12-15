from typing import Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class RoomBase(BaseModel):
    room_num :int
    floor:int
    room_type_id:int
    status: bool

class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    room_num :Optional[int]=None
    floor:Optional[int]=None
    room_type_id:Optional[int]=None
    status :Optional[bool]=None

class RoomResponse(RoomBase):
    id:int
    room_type_id:int
    status:bool
    model_config = ConfigDict(from_attributes=True)

    

    

