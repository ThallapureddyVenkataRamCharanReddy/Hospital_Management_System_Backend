from datetime import datetime, timezone
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, get_user_by_id, require_role
from app.models.admission import admission
from app.models.patient import patient
from app.models.room import room
from app.models.user import user
from app.schemas.admission import AdmissionCreate, AdmissionResponse

controllers = APIRouter(prefix="/admission", tags=["Admission"])


@controllers.post("/", response_model=AdmissionResponse, status_code=status.HTTP_201_CREATED)
def create_admission(
    payload: AdmissionCreate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("admin", "receptionist"))],
):
    if not db.query(patient).filter(patient.patient_id == payload.patient_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    if not get_user_by_id(db, payload.assigned_dept_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assigned doctor not found")
    if not get_user_by_id(db, payload.assigned_receptionist_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assigned receptionist not found")

    if payload.roomid is not None:
        target_room = db.query(room).filter(room.id == payload.roomid).first()
        if not target_room:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
        if not target_room.status:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Room is already occupied")
        target_room.status = False

    new_admission = admission(**payload.model_dump(exclude_none=True))
    db.add(new_admission)
    db.commit()
    db.refresh(new_admission)
    return new_admission


@controllers.get("/", response_model=list[AdmissionResponse])
def list_admissions(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 100,
):
    return db.query(admission).offset(skip).limit(limit).all()


@controllers.get("/{admission_id}", response_model=AdmissionResponse)
def get_admission(
    admission_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(get_current_user)],
):
    existing = db.query(admission).filter(admission.id == admission_id).first()
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admission not found")
    return existing



@controllers.patch("/{admission_id}/allocate_room",response_model=AdmissionResponse)
def allocate_room(admission_id:int,room_id:int,db:Annotated[Session,Depends(get_db)],_: Annotated[user,Depends(require_role("admin","doctor"))]):
    existing = db.query(admission).filter(admission.id == admission_id).first()
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admission not found")
    if existing.datetime_leaved is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Patient is already discharged")

    new_room = db.query(room).filter(room.id == room_id).first()
    if not new_room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    if not new_room.status:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Room is already occupied")

    if existing.roomid is not None and existing.roomid != new_room.id:
        old_room = db.query(room).filter(room.id == existing.roomid).first()
        if old_room:
            old_room.status = True
    existing.roomid = new_room.id
    new_room.status = False
    db.commit()
    db.refresh(existing)
    return existing


@controllers.patch("/{admission_id}/discharge", response_model=AdmissionResponse)
def discharge_patient(
    admission_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[user, Depends(require_role("doctor", "receptionist", "admin"))],
):
    existing = db.query(admission).filter(admission.id == admission_id).first()
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admission not found")
    if existing.datetime_leaved is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Patient is already discharged")

    existing.datetime_leaved = datetime.now(timezone.utc)
    if existing.roomid is not None:
        assigned_room = db.query(room).filter(room.id == existing.roomid).first()
        if assigned_room:
            assigned_room.status = True

    db.commit()
    db.refresh(existing)
    return existing
