from sqlalchemy.orm import Mapped,mapped_column,DeclarativeBase,relationship
from sqlalchemy import String,ForeignKey, Column, Integer,func,DateTime
from app.core.database import Base
from datetime import datetime

class prescription(Base):
    __tablename__="prescription"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    admission_id: Mapped[int] = mapped_column( ForeignKey("admission.id"))
    medicine_id:Mapped[int]=mapped_column(ForeignKey("medicine.id"))
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    prescribed_doc_id:Mapped[int]=mapped_column(ForeignKey("user.id"))
    description :Mapped[str]=mapped_column(String(300))
    issued_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)

   

    