from datetime import datetime,timezone,timedelta
from typing import Annotated
from fastapi import APIRouter,Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from app.core.database import get_db
from app.models.user import user
import os


SECRET_KEY="a9f4e2c8b1d70635e8a4c9f2b7d10483e6a9c2f5b8d01347e9a2c6f1b4d80539"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRES_MINUTES=480

oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/auth/token")


password_hash = PasswordHash.recommended()

def get_user_by_id(db:Session,user_id:int)->user|None:
    return db.query(user).filter(user.id==user_id).first()


def create_access_token(data:dict,expires_delta:timedelta|None=None)->str:
    encode=data.copy()
    expire=datetime.now(timezone.utc)+(expires_delta or timedelta(minutes=30) )
    encode.update({"exp":expire})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)


def get_current_user(token:Annotated[str,Depends(oauth2_scheme)],db:Annotated[Session,Depends(get_db)])->user:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        user_id:str|None=payload.get("sub")
        if user_id is None:
            raise credentials_exception
        uid=int(user_id)
    except(InvalidTokenError,ValueError):
        raise credentials_exception
    curr_user=get_user_by_id(db,uid)
    if curr_user is None:
        raise credentials_exception
    return curr_user


def require_role(*allowed_roles:str):
    allowed={r.lower() for r in allowed_roles}
    def role_checker(current_user: Annotated[user, Depends(get_current_user)]) -> user:
        if current_user.role.lower() not in allowed:
            raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this action",
            )
        return current_user

    return role_checker



        