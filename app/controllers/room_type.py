from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.room_type import room_type
from app.models.user import user
from app.schemas.room_type import RoomTypeCreate, RoomTypeResponse, RoomTypeUpdate

controllers=APIRouter(prefix="/room_type",tags=["Room_Type"])

@controllers.post("/",response_model=RoomTypeResponse,status_code=status.HTTP_201_CREATED)
def create(payload:RoomTypeCreate,db:Annotated[Session,Depends(get_db)],_:Annotated[user,Depends(require_role("admin"))]):
    existing=db.query(room_type).filter(room_type.type_name==payload.type_name).first()
    if existing:
        raise(
            HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room type eith this name Exists"
            )
        )
    new_rt=room_type(**payload.model_dump())
    db.add(new_rt)
    db.commit()
    db.refresh(new_rt)
    return new_rt


@controllers.get("/",response_model=list[RoomTypeResponse])
def list_room_types( db:Annotated[Session,Depends(get_db)],_:Annotated[user,Depends(get_current_user)]):
    return db.query(room_type).all()

@controllers.get("/{room_type_id}",response_model=RoomTypeResponse)
def get_room_type(room_type_id:int,db:Annotated[Session,Depends(get_db)],_:Annotated[user,Depends(get_current_user)]):
    exist=db.query(room_type).filter(room_type.id==room_type_id).first()
    if not exist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room Type  is not exist"            
        )
    return exist


@controllers.patch("/{room_type_id}",response_model=RoomTypeResponse)
def update_room_type(room_type_id:int,payload:RoomTypeUpdate,db:Annotated[Session,Depends(get_db)],_:Annotated[user,Depends(require_role("admin"))]):
    existing=db.query(room_type).filter(room_type.id==room_type_id).first()
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room Type  is not exist"            
        )
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(existing, field, value)
    db.commit()
    db.refresh(existing)
    return existing


@controllers.delete("/{room_type_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room_type(room_type_id:int,db:Annotated[Session,Depends(get_db)],_:Annotated[user,Depends(require_role("admin"))] ):
    exist=db.query(room_type).filter(room_type.id==room_type_id).first()
    if not exist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room Type is not exist"
        )
    db.delete(exist)
    db.commit()



