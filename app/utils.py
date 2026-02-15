from fastapi.security import OAuth2PasswordBearer
from app.schemas import UserLogin
from pwdlib import PasswordHash
from pydantic import BaseModel
from sqlalchemy import select

from app import models
from app.database import SessionLocal

from passlib.context import CryptContext


SECRET_KEY = "1de6696dfa5858964dd3b9020b660bea06b4110c962484498452696682854dec"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class Token(BaseModel):
    access_token: str
    token_type: str

password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)

def authenticate_user(credential: UserLogin):
    
    with SessionLocal() as session:
        
        username = credential.username
        password = credential.password
        
        stmt = select(models.User).where(models.User.username == username)
        result = session.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            return False
        
        # Erro aqui
        if not verify_password(password, user.password):
            return False
        
        return user
    
