from sqlalchemy.orm import Mapped,mapped_column,DeclarativeBase,relationship
from sqlalchemy import String,ForeignKey, Column, Integer,CheckConstraint,Text
from app.core.database import Base

    



class user(Base):
    __tablename__="user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str]=mapped_column(String(100),nullable=False)
    email:Mapped[str]=mapped_column(String(40),nullable=False,unique=True)
    password:Mapped[str]=mapped_column(Text,nullable=False)
    role: Mapped[str]=mapped_column(String(40),index=True)
    dept:Mapped[str]=mapped_column(String(10),nullable=False)

   
    

    


   

    