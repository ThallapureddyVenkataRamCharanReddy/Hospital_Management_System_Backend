from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.room import room
from app.models.room_type import room_type
from app.models.user import user
from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate

controllers = APIRouter(prefix="/rooms", tags=["rooms"])

@controllers.post("/",response_model=RoomResponse,status_code=status.HTTP_201_CREATED)
def create_room(payload:RoomCreate,db:Annotated[Session,Depends(get_db)],_:Annotated[user,Depends(require_role("admin"))]):
    room_type_exist=db.query(room_type).filter(room_type.id==payload.room_type_id).first()
    if not room_type_exist :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room type  NOT FOUND"
        )
    room_exist=db.query(room).filter(room.room_num==payload.room_num).first()
    if room_exist:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room Num Already Exists"
        )
    new_room=room(**payload.model_dump())
    db.add(new_room)
    db.commit()
    db.refresh(new_room)
    return new_room


@controllers.get("/",response_model=list[RoomResponse])
def list_of_rooms(db:Annotated[Session,Depends(get_db)],_:Annotated[user,Depends(get_current_user)]):
    return db.query(room).all()



@controllers.get("/{get_room_id}",response_model=RoomResponse)
def  get_room_by_id(get_room_id:int,db:Annotated[Session,Depends(get_db)],_:Annotated[user,Depends(get_current_user)]):
    exist=db.query(room).filter(room.id==get_room_id).first()
    if not exist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room ID Not Found"
        )
    return exist


@controllers.patch("/{room_id}", response_model=RoomResponse)
def Room_Update(room_id: int, payload: RoomUpdate, db: Annotated[Session, Depends(get_db)], _: Annotated[user, Depends(require_role("admin"))]):
    existing = db.query(room).filter(room.id == room_id).first()
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room NOT FOUND"
        )
    
    for field,value in payload.model_dump(exclude_unset=True).items():
        setattr(existing,field,value)
    db.commit()
    db.refresh(existing)

    return existing

@controllers.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(room_id: int, db: Annotated[Session, Depends(get_db)], _: Annotated[user, Depends(require_role("admin"))]):
    existing = db.query(room).filter(room.id == room_id).first()
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room NOT FOUND"
        )
    db.delete(existing)
    db.commit()