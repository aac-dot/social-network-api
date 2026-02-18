
from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status

from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.database import SessionLocal, get_db
from app.schemas import Token, UserLogin, UserResponse
from app.oauth2 import ACCESS_TOKEN_EXPIRE_MINUTES, authenticate_user, create_token, verify_password

router = APIRouter(tags=["Authentication"])

@router.post("/login", response_model=Token)
def login(credential: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):

    # user = authenticate_user(credential)
    username = credential.username
    password = credential.password
    
    # Check if the user exists in database
    stmt = select(models.User).where(models.User.username == username)
    result = db.execute(stmt)
    user = result.scalar_one_or_none()

    # Check if an user exists
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Invalid credentials for the user {credential.username}")
    
    # Check if the password passed to is valid to the register one.
    if not verify_password(password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Invalid credentials for the user {credential.username}")
    
    expiration = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    access_token, expiration_time = create_token(data={"user_id": user.id}, expires_delta=expiration)
    
    return Token(access_token=access_token, token_type="bearer")