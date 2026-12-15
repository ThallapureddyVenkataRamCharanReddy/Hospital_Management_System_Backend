from datetime import datetime, timezone, timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    ACCESS_TOKEN_EXPIRES_MINUTES,
    create_access_token,
    get_current_user,
    get_user_by_id,
    password_hash,
)
from app.models.user import user
from app.models.staff_attendence import staff
from app.schemas.user import UserCreate, UserResponse

controllers=APIRouter(prefix="/auth", tags=["Authentication"])


class Token(BaseModel):
    access_token: str
    token_type: str


@controllers.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Annotated[Session, Depends(get_db)]):
    existing=db.query(user).filter(user.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )

    new_user = user(
        name=payload.name,
        email=payload.email,
        password=password_hash.hash(payload.password),
        role=payload.role,
        dept=payload.dept,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
@controllers.post("/token",response_model=Token)
def login(formdata:Annotated[OAuth2PasswordRequestForm,Depends()],db:Annotated[Session,Depends(get_db)]):
    existing=db.query(user).filter(user.email==formdata.username).first()
    if not existing or not password_hash.verify(formdata.password,existing.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token=create_access_token(
        data={"sub":str(existing.id)},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRES_MINUTES),
    )
    return Token(access_token=access_token,token_type="bearer")


    
@controllers.get("/me",response_model=UserResponse)
def read_curr_user(curr_user:Annotated[user,Depends(get_current_user)]):
    return curr_user

@controllers.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    existing = get_user_by_id(db, user_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return existing

