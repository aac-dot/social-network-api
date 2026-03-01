from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from sqlalchemy.orm import Session
from app import models
from app.database import get_db
from app.schemas import PostCreate, PostResponse, PostUpdate
from app.oauth2 import get_current_active_user

# tags is use in the swagger ui
router = APIRouter(prefix="/posts", tags=["Posts"])

@router.get("/", response_model=list[PostResponse])
def get_posts(current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db), limit: int = 5, offset: int = 0, search: Optional[str] = ""):
    
    if search != "":
        pass
    
    posts = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.owner_id == current_user.id).limit(limit).offset(offset).all()
    
    if not posts:
        # TODO - Definir um modelo de resposta para erro
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="There are no posts")
    
    return posts

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostResponse)
def create_post(post: PostCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_active_user)):

    try:
        
        new_post = models.Post(**post.model_dump())
        new_post.owner_id = current_user.id
        db.add(new_post)
        db.commit()
        db.refresh(new_post)

        return new_post
    
    except IntegrityError as e:
        print(e)
        raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail=f"Post with title '{new_post.title}' already exists")
    

@router.get("/{id}", response_model=PostResponse)
def get_post(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_active_user)):
    
    post = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(
        models.Post.id == id,
        models.Post.owner_id == current_user.id
    ).first()

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")
    
    return post

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_active_user)):

    post_to_delete = db.query(models.Post).filter(
        models.Post.id == id,
        models.Post.owner_id == current_user.id
    ).first()

    if post_to_delete is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")

    db.delete(post_to_delete)
    db.commit()

@router.put("/{id}", response_model=PostResponse)
def update_post(id: int, post: PostUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_active_user)):

    post_query = db.query(models.Post).filter(
        models.Post.id == id,
        models.Post.owner_id == current_user.id
    )
    
    if post_query.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")
    
    post_query.update(post.model_dump(), synchronize_session=False)
    
    db.commit()
    
    return post_query.first()



