from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, get_user_by_id, require_role
from app.models.patient import patient
from app.models.user import user
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate

controllers = APIRouter(prefix="/patient", tags=["Patient"])


@controllers.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin", "receptionist"))],
):
    if not get_user_by_id(db, payload.assigned_dept_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
              detail="Assigned doctor/staff not found")
    new_patient = patient(**payload.model_dump())
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return new_patient


@controllers.get("/", response_model=list[PatientResponse])
def list_patients(
    db:Annotated[Session, Depends(get_db)],
    _:Annotated[user, Depends(get_current_user)],
    skip:int=0,
    limit:int=100,
):
    return db.query(patient).offset(skip).limit(limit).all()


@controllers.get("/{patient_id}", response_model=PatientResponse)
def get_patient(
    patient_id:int,
    db:Annotated[Session, Depends(get_db)],
    _:Annotated[user, Depends(get_current_user)],
):
    existing=db.query(patient).filter(patient.patient_id == patient_id).first()
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Patient not found")
    return existing


@controllers.patch("/{patient_id}", response_model=PatientResponse)
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin", "receptionist"))],
):
    existing = db.query(patient).filter(patient.patient_id == patient_id).first()
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Patient not found")
    updates=payload.model_dump(exclude_unset=True)

    if "assigned_dept_id" in updates and not get_user_by_id(db, updates["assigned_dept_id"]):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assigned doctor/staff not found")
    for field, value in updates.items():
        setattr(existing, field, value)
    db.commit()
    db.refresh(existing)
    return existing



@controllers.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin"))],
):
    existing = db.query(patient).filter(patient.patient_id == patient_id).first()
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    db.delete(existing)
    db.commit()
