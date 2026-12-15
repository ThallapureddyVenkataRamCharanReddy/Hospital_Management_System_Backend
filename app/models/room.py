from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Boolean, ForeignKey, Integer
from app.core.database import Base
from typing import Optional

class room(Base):
    __tablename__="room"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    room_num:Mapped[int]=mapped_column(Integer,unique=True,nullable=False)
    floor :Mapped[int]=mapped_column(Integer,nullable=False)
    days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    room_type_id:Mapped[int]=mapped_column(ForeignKey("room_type.id"))
    status:Mapped[bool]=mapped_column(Boolean,default=True,nullable=False)

   

    