from sqlalchemy.orm import Mapped,mapped_column,relationship
from sqlalchemy import String,ForeignKey, Column, Integer,DateTime,func
from typing import Optional
from app.core.database import Base
from datetime import datetime
from typing import TYPE_CHECKING
        

class admission(Base):
    __tablename__="admission"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    patient_id: Mapped[int] = mapped_column( ForeignKey("patient.patient_id"))
    assigned_dept_id:Mapped[int]=mapped_column(ForeignKey("user.id"))
    assigned_receptionist_id:Mapped[int]=mapped_column(ForeignKey("user.id")) 
    roomid:Mapped[int]=mapped_column(ForeignKey("room.id"),nullable=False)
    datetime_joined:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    datetime_leaved: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)  
    
