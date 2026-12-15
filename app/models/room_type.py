from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Numeric
from app.core.database import Base
from decimal import Decimal
from typing import Optional


class room_type(Base):
    __tablename__ = "room_type"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    type_name: Mapped[str] = mapped_column(String(25), nullable=False, unique=True)
    daily_rate: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))





    

    

    