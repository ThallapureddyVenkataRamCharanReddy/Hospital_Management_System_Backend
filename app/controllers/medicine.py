from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.medicine import medicine
from app.models.user import user
from app.schemas.medicine import MedicineCreate, MedicineResponse, MedicineUpdate

controllers=APIRouter(prefix="/medicine", tags=["Medicines"])


@controllers.post("/", response_model=MedicineResponse, status_code=status.HTTP_201_CREATED)
def create_medicine(
    payload:MedicineCreate,
    db:Annotated[Session, Depends(get_db)],
    _:Annotated[user, Depends(require_role("admin"))],
):
    new_med=medicine(**payload.model_dump())
    db.add(new_med)
    db.commit()
    db.refresh(new_med)
    return new_med

@controllers.get("/",response_model=list[MedicineResponse])
def list_medicines(
    db:Annotated[Session, Depends(get_db)],
    _:Annotated[user, Depends(get_current_user)],
    skip:int = 0,
    limit:int = 100,):
    return db.query(medicine).offset(skip).limit(limit).all()


@controllers.get("/{medicine_id}", response_model=MedicineResponse)
def get_medicine(
    medicine_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(get_current_user)],
):
    med = db.query(medicine).filter(medicine.id==medicine_id).first()
    if not med:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine not found")
    return med


@controllers.patch("/{medicine_id}", response_model=MedicineResponse)
def update_medicine(
    medicine_id: int,
    payload: MedicineUpdate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin"))]):
    med = db.query(medicine).filter(medicine.id==medicine_id).first()
    if not med:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(med, field, value)
    db.commit()
    db.refresh(med)
    return med


@controllers.delete("/{medicine_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_medicine(
    medicine_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin"))],
):
    med = db.query(medicine).filter(medicine.id==medicine_id).first()
    if not med:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine not found")
    db.delete(med)
    db.commit()

    

