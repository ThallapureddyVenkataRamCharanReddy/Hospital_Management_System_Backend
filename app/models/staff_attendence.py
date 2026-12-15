from sqlalchemy.orm import Mapped,mapped_column,DeclarativeBase,relationship
from sqlalchemy import DateTime, String,ForeignKey, Column, Integer,CheckConstraint
from datetime import datetime
from typing import List,Optional
from app.core.database import Base


class staff(Base):
    __tablename__="staff"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    userid: Mapped[int] =mapped_column(ForeignKey("user.id"))
    login_at: Mapped[Optional[datetime]]=mapped_column(DateTime(timezone=True))
    logout_at: Mapped[Optional[datetime]]=mapped_column(DateTime(timezone=True))
    user=relationship("user")
  

    