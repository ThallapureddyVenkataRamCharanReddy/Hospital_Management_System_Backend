from sqlalchemy.orm import Mapped,mapped_column,DeclarativeBase,relationship
from sqlalchemy import String,ForeignKey, Column, Integer,CheckConstraint,Numeric
from decimal import Decimal
from app.core.database import Base


class medicine(Base):
    __tablename__="medicine"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    medicine_name:Mapped[str]=mapped_column(String(100),nullable=False)
    stock_quantity: Mapped[int] = mapped_column(Integer)
    total_amount:Mapped[Decimal]=mapped_column(Numeric(10,2))




    

    