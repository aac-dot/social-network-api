from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.exc import IntegrityError

from sqlalchemy.orm import Session
from app import models
from app.database import get_db
from app.schemas import PostCreate, PostResponse, PostUpdate, TokenData
from app.oauth2 import get_current_active_user

# tags is use in the swagger ui
router = APIRouter(prefix="/posts", tags=["Posts"])

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

@router.get("/", response_model=list[PostResponse])
def get_posts(current_user: Annotated[models.User, Depends(get_current_active_user)], db: Session = Depends(get_db)):
    
    print("get_posts: current_user", current_user)
    
    posts = db.query(models.Post).all()

    print(posts)
    
    if not posts:
        # TODO - Definir um modelo de resposta para erro
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="There are no posts")

    return posts

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostResponse)
def create_post(post: PostCreate, db: Session = Depends(get_db), get_current_user = Depends(get_current_active_user)):

    try:
        new_post = models.Post(**post.model_dump())
        db.add(new_post)
        db.commit()
        db.refresh(new_post)

        return new_post
    
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail=f"Post with title '{new_post.title}' already exists")
    

@router.get("/{id}", response_model=PostResponse)
def get_post(id: int, db: Session = Depends(get_db), get_current_user: int = Depends(get_current_active_user)):

    post = db.get(models.Post, id)

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")
    
    return post

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db), get_current_user: int = Depends(get_current_active_user)):

    post_to_delete = db.get(models.Post, id)

    if post_to_delete is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")

    db.delete(post_to_delete)
    db.commit()

@router.put("/{id}", response_model=PostResponse)
def update_post(id: int, post: PostUpdate, db: Session = Depends(get_db), get_current_user: int = Depends(get_current_active_user)):

    #post_to_update = db.get(models.Post, id)
    post_to_update = db.query(models.Post).filter(models.Post.id == id)
    
    if post_to_update is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")
    
    post_to_update.update(post.model_dump())
    
    db.commit()
    
    updated_post = db.get(models.Post, id)
    return updated_post



