from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, conint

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

# class Token(BaseModel):
#     access_token: str
#     expiration_time: str
class Token(BaseModel):
    access_token: str
    token_type: str
    
class TokenData(BaseModel):
    id: Optional[int] = None
    
    
class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True
    
class Post(PostBase):
    id: int
    created_at: datetime
    updated_at: datetime
    owner_id: int
    owner: UserResponse

class StandardResponse(BaseModel):
    status: str
    message: str

class PostCreate(PostBase):
    pass

class PostUpdate(PostBase):
    content: str
    published: Optional[bool] = False

class PostResponse(BaseModel):
    Post: Post
    votes: int
    
    
##### VOTE #####
class VoteBase(BaseModel):
    post_id: int
    direction: int
    
class VoteResponse(VoteBase):
    pass

class VoteRequest(VoteBase):
    pass

