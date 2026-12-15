import os
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import create_engine


dburl="postgresql+psycopg://postgres:ram@localhost:5432/hm_db"
engine=create_engine(dburl)
session=sessionmaker(engine)
class Base(DeclarativeBase):
    pass    
    
def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()