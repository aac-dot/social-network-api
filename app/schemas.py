from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, EmailStr, SecretStr


class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True

class StandardResponse(BaseModel):
    status: str
    message: str

class PostCreate(PostBase):
    pass

class PostUpdate(PostBase):
    content: str
    published: Optional[bool] = False

class PostResponse(PostBase):
    id: int
    created_at: datetime
    updated_at: datetime


class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime

class UserLogin(BaseModel):
    username: str
    password: str
