from datetime import datetime, timedelta
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.schemas import TokenData, UserLogin
from pwdlib import PasswordHash
from pydantic import BaseModel
from sqlalchemy import select
import jwt
from pytz import timezone

from app import models
from app.database import SessionLocal
from app.config import secret_key

from passlib.context import CryptContext

SECRET_KEY = secret_key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)

def authenticate_user(credential: UserLogin):
    
    username = credential.username
    password = credential.password
    
    user = get_user(username)

    if not user:
        return False
    
    # Erro aqui
    if not verify_password(password, user.password):
        return False
    
    return user
    
def create_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    
    # Use the expires_delta passed to or use the default one.
    # Token is valid to current time + x minutes
    if expires_delta:
        expire = datetime.now(timezone('America/Sao_Paulo')) + expires_delta
    else:
        expire = datetime.now(timezone('America/Sao_Paulo')) + timedelta(minutes=15)
    
    # Add the field expiration_time to the dict
    to_encode.update({"exp": expire})
    
    # Create the jwt token using the secret key and algorithm.
    # TODO - Search for better solution to store these one
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt, expire.ctime()

def get_user(id: str) -> models.User | None:
    with SessionLocal() as session:
        
        stmt = select(models.User).where(models.User.id == id)
        result = session.execute(stmt)
        
        return result.scalar_one_or_none()

"""
    Verify if the token is valid or not
"""
def _get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                          detail=f"Could not validate credentials", 
                                          headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        user_id = payload.get("user_id")
        
        if user_id is None:
            raise credentials_exception
        
        token_data = TokenData(id=user_id)
        
    except jwt.InvalidTokenError as e:
        raise credentials_exception
    
    user = get_user(id=token_data.id)
    
    if user is None:
        raise credentials_exception
    
    return user


def get_current_active_user(current_user: Annotated[models.User, Depends(_get_current_user)]):
    print("Inside get_current_active_user")
    if current_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                            detail=f"Could not validate credentials", 
                            headers={"WWW-Authenticate": "Bearer"})
    return current_user