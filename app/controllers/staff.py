from datetime import datetime, timezone
from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.staff_attendence import staff
from app.models.user import user
from app.schemas.staff_attendence import StaffAttendenceResponse

staff_controllers = APIRouter(prefix="/staff", tags=["Staff Attendance"])


@staff_controllers.post("/log-in", response_model=StaffAttendenceResponse, status_code=status.HTTP_201_CREATED)
def log_in(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[user, Depends(get_current_user)],
):
    open_shift = (
        db.query(staff)
        .filter(staff.userid == current_user.id, staff.logout_at.is_(None))
        .first()
    )
    if open_shift:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already loggedin",
        )
    record = staff(userid=current_user.id, login_at=datetime.now(timezone.utc))
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@staff_controllers.patch("/log-out", response_model=StaffAttendenceResponse)
def log_out(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[user, Depends(get_current_user)],
):
    open_shift = (
        db.query(staff)
        .filter(staff.userid == current_user.id, staff.logout_at.is_(None))
        .order_by(staff.id.desc())
        .first()
    )
    if not open_shift:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active log-in found",
        )
    open_shift.logout_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(open_shift)
    return open_shift


@staff_controllers.get("/", response_model=list[StaffAttendenceResponse])
def list_attendance(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[user, Depends(get_current_user)],
    userid: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
):
    query=db.query(staff)
    if current_user.role.lower() != "admin":
        query = query.filter(staff.userid == current_user.id)
    elif userid is not None:
        query = query.filter(staff.userid == userid)
    return query.offset(skip).limit(limit).all()
