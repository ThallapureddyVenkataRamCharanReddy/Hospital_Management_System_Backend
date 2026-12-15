from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, get_user_by_id, require_role
from app.models.admission import admission
from app.models.medicine import medicine
from app.models.prescription import prescription
from app.models.user import user
from app.schemas.prescription import PrescriptionCreate, PrescriptionResponse

controllers = APIRouter(prefix="/prescription", tags=["Prescription"])


@controllers.post("/", response_model=PrescriptionResponse, status_code=status.HTTP_201_CREATED)
def create_prescription(
    payload:PrescriptionCreate,
    db:Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("doctor"))],
):
    if payload.quantity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be positive")
    if not db.query(admission).filter(admission.id==payload.admission_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admission not found")
    if not get_user_by_id(db, payload.prescribed_doc_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prescribing doctor not found")

    med=db.query(medicine).filter(medicine.id==payload.medicine_id).first()
    if not med:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medicine not found")
    if med.stock_quantity < payload.quantity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient medicine stock")

    med.stock_quantity-=payload.quantity
    new_prescription=prescription(**payload.model_dump(exclude_none=True))
    db.add(new_prescription)
    db.commit()
    db.refresh(new_prescription)
    return new_prescription


@controllers.get("/", response_model=list[PrescriptionResponse])
def list_prescriptions(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(get_current_user)],
    admission_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(prescription)
    if admission_id is not None:
        query = query.filter(prescription.admission_id == admission_id)
    return query.offset(skip).limit(limit).all()


@controllers.get("/{prescription_id}", response_model=PrescriptionResponse)
def get_prescription(
    prescription_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(get_current_user)],
):
    existing = db.query(prescription).filter(prescription.id == prescription_id).first()
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prescription not found")
    return existing


@controllers.delete("/{prescription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prescription(
    prescription_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("doctor", "admin"))],
):
    existing = db.query(prescription).filter(prescription.id == prescription_id).first()
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prescription not found")
    db.delete(existing)
    db.commit()
