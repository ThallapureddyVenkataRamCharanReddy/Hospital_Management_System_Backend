from datetime import datetime, timezone,timedelta
from decimal import Decimal
import math
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.admission import admission
from app.models.invoice import invoice
from app.models.medicine import medicine
from app.models.patient import patient
from app.models.prescription import prescription
from app.models.room import room
from app.models.room_type import room_type
from app.models.user import user
from app.schemas.invoice import InvoiceCreate, InvoiceResponse

invoice_controllers = APIRouter(prefix="/invoice", tags=["Invoice"])


@invoice_controllers.post("/", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def create_invoice(
    payload: InvoiceCreate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin", "receptionist"))],
):
    if not db.query(patient).filter(patient.patient_id == payload.patid).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    if not db.query(admission).filter(admission.id == payload.admission_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admission not found")
    if payload.room_id is not None and not db.query(room).filter(room.id == payload.room_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")

    new_invoice=invoice(**payload.model_dump(exclude_none=True))
    db.add(new_invoice)
    db.commit()
    db.refresh(new_invoice)
    return new_invoice


@invoice_controllers.post("/generate/{admission_id}", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def generate_invoice(
    admission_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin", "receptionist"))],
    consultation_fee: Decimal = Decimal("0.00"),
):
    adm = db.query(admission).filter(admission.id == admission_id).first()
    if not adm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admission not found")

    if consultation_fee < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Consultation fee cannot be negative")

    room_fee = Decimal("0.00")
    if adm.roomid is not None:
        rm = db.query(room).filter(room.id == adm.roomid).first()
        if rm:
            rt = db.query(room_type).filter(room_type.id == rm.room_type_id).first()
            if rt:
                end_time = adm.datetime_leaved 
                stay_days = max(1, -((adm.datetime_joined - end_time) // timedelta(days=1)))
                room_fee = Decimal(rt.daily_rate) * stay_days

    medicine_fee = Decimal("0.00")
    prescriptions_list = db.query(prescription).filter(prescription.admission_id == admission_id).all()
    for p in prescriptions_list:
        med = db.query(medicine).filter(medicine.id == p.medicine_id).first()
        if med:
            medicine_fee += med.total_amount * p.quantity

    total = consultation_fee + room_fee + medicine_fee

    new_invoice = invoice(
        patid=adm.patient_id,
        admission_id=adm.id,
        consultation_fee=consultation_fee,
        room_fee=room_fee,
        medicine_fee=medicine_fee,
        totalamount=total,
        room_id=adm.roomid,
    )
    db.add(new_invoice)
    db.commit()
    db.refresh(new_invoice)
    return new_invoice


@invoice_controllers.get("/", response_model=list[InvoiceResponse])
def list_invoices(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 100,
):
    return db.query(invoice).offset(skip).limit(limit).all()


@invoice_controllers.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(
    invoice_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(get_current_user)],
):
    existing = db.query(invoice).filter(invoice.id == invoice_id).first()
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")
    return existing


@invoice_controllers.delete("/{invoice_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_invoice(
    invoice_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin"))],
):
    existing = db.query(invoice).filter(invoice.id == invoice_id).first()
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")
    db.delete(existing)
    db.commit()
