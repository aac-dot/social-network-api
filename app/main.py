
from datetime import datetime
import sys
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.exc import OperationalError, IntegrityError
from pydantic import BaseModel
from sqlalchemy import select, update
from sqlalchemy.orm import Session


from app import config, models
from app.database import engine, get_db, Base
from app.models import Post

try:
    # Create, in the database, the models that are in models
    models.Base.metadata.create_all(bind=engine)
except OperationalError as e:
    print('Erro ao conectar no banco:', e)
    sys.exit(1)

app = FastAPI(debug=True)

class Post(BaseModel):
    title: str
    content: str
    published: bool = True
    created_at: datetime = datetime.now()



class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    published: bool
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }

my_posts = []

def find_post(id: int) -> Post:
    for p in my_posts:
        if p['id'] == id:
            return {"data": p}
              
    return None

def find_post_with(id):
    for i, p in enumerate(my_posts):
        if p['id'] == id:
            return i
        
@app.get("/allposts")
def get_all_posts(session: Session = Depends(get_db)):
    sql_alchemy_database = f"postgresql://{config.db_user}:{config.db_password}@{config.db_url}/{config.db_name}"
    print(sql_alchemy_database)
    
    return my_posts


@app.get("/posts", response_model=PostResponse)
def get_posts(db: Session = Depends(get_db)):
   
    posts = db.query(models.Post).all()
    """ 
    find_all_posts = select(models.Post)
    my_posts = db.execute(find_all_posts).all()
    posts = []
    for row in my_posts:
        posts.append(row) """

    print(posts)
    
    if not posts:
        # TODO - Definir um modelo de resposta para erro
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="There are no posts")

    return {"data": posts}

@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_post(post: Post, db: Session = Depends(get_db)):

    try:
        new_post = models.Post(**post.model_dump())
        db.add(new_post)
        db.commit()
        db.refresh(new_post)
        return {"data": new_post}
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail=f"Post with title '{new_post.title}' already exists")
    

@app.get("/posts/{id}")
def get_post(id: int, db: Session = Depends(get_db)):

    post = db.get(models.Post, id)

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")
        
    return {"data": post}

@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db)):

    post_to_delete = db.get(models.Post, id)

    if post_to_delete is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")

    db.delete(post_to_delete)
    db.commit()

@app.put("/posts/{id}")
def update_post(id: int, post: Post, db: Session = Depends(get_db)):

    #post_to_update = db.get(models.Post, id)
    post_to_update = db.query(models.Post).filter(models.Post.id == id)
    
    if post_to_update is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")
    
    post_to_update.update(post.model_dump())
    
    db.commit()
    
    return {"data": db.get(models.Post, id)}

    
    # return {"data": result.all()}
    
    # post_to_update.update(post.model_dump())
    # post = models.Post()
    # post.id = post_to_update.id
    # post.title = post_to_update.title
    # post.content = post_to_update.content
    # post.
    # db.commit()
    # return {"data": post_to_update}