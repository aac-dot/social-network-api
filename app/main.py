

import sys

from fastapi import Depends, FastAPI, HTTPException, Request, status
from sqlalchemy.exc import OperationalError, IntegrityError

from sqlalchemy.orm import Session


from app import models
from app.auth import authenticate_user, get_password_hash
from app.database import engine, get_db, Base
import app.models as models
from app.schemas import PostCreate, PostResponse, PostUpdate, UserCreate, UserResponse

try:
    # Create, in the database, the models that are in models
    models.Base.metadata.create_all(bind=engine)
except OperationalError as e:
    print('Erro ao conectar no banco:', e)
    sys.exit(1)

app = FastAPI(debug=True)

@app.get("/token")
def authenticate():
    user = authenticate_user("SuperCoolUser101", "superhardpassword")
    if user:
        print(user)
        return {"data": "Ok"}


@app.get("/posts", response_model=list[PostResponse])
def get_posts(db: Session = Depends(get_db),):
   
    posts = db.query(models.Post).all()

    print(posts)
    
    if not posts:
        # TODO - Definir um modelo de resposta para erro
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="There are no posts")

    return posts

@app.post("/posts", status_code=status.HTTP_201_CREATED, response_model=PostResponse)
def create_post(post: PostCreate, db: Session = Depends(get_db)):

    try:
        new_post = models.Post(**post.model_dump())
        db.add(new_post)
        db.commit()
        db.refresh(new_post)

        return new_post
    
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail=f"Post with title '{new_post.title}' already exists")
    

@app.get("/posts/{id}", response_model=PostResponse)
def get_post(id: int, db: Session = Depends(get_db)):

    post = db.get(models.Post, id)

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")
    
    return post

@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db)):

    post_to_delete = db.get(models.Post, id)

    if post_to_delete is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")

    db.delete(post_to_delete)
    db.commit()

@app.put("/posts/{id}", response_model=PostResponse)
def update_post(id: int, post: PostUpdate, db: Session = Depends(get_db)):

    #post_to_update = db.get(models.Post, id)
    post_to_update = db.query(models.Post).filter(models.Post.id == id)
    
    if post_to_update is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")
    
    post_to_update.update(post.model_dump())
    
    db.commit()
    
    updated_post = db.get(models.Post, id)
    return updated_post



@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):

    try:
        hashed_password = get_password_hash(user.password)
        user.password = hashed_password
        
        new_user = models.User(**user.model_dump())
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user
    
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail=f"User already exists")
    
@app.get("/users/{id}", response_model=UserResponse)
def get_user(id: int, db: Session = Depends(get_db)):

    # TODO - Create a search by the username and/or email passed on parameters
    user = db.get(models.User, id)

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {id} not found")
    
    return user