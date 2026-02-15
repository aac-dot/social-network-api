
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.schemas import UserLogin
from app.utils import authenticate_user

router = APIRouter(tags=["Authentication"])

@router.post("/login")
def login(credential: UserLogin, db: Session = Depends(get_db)):

    user = authenticate_user(credential)

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Invalid credentials for the user {credential.username}")
    
    return {"message": "User logged"}