from sqlalchemy.orm import Mapped,mapped_column,DeclarativeBase,relationship
from sqlalchemy import String,ForeignKey, Column, Integer,DateTime,func
from app.core.database import Base
from datetime import datetime

class patient(Base):
    __tablename__="patient"

    patient_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str]=mapped_column(String(100),nullable=False)
    age: Mapped[int] = mapped_column(Integer,nullable=False)
    assigned_dept_id:Mapped[int]=mapped_column(ForeignKey("user.id"))
    phone_no:Mapped[str]=mapped_column(String(10),nullable=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())


    

    