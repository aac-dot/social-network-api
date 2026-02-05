
from datetime import datetime
from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session


from app import config, models
from app.database import engine, get_db
from app.models import Post

# Create, in the database, the models that are in models
models.Base.metadata.create_all(bind=engine)

app = FastAPI(debug=True)

class Post(BaseModel):
    title: str
    content: str
    published: bool = True
    created_at: datetime = datetime.now()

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
    return {"data": my_posts}


@app.get("/posts")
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="There are no posts")

    return {"data": posts}

@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_post(request: Request, response: Response, post: Post, db: Session = Depends(get_db)):
    
    new_post = models.Post(**dict(post))

    db.add(new_post)

    db.commit()

    return {"data": new_post}

@app.get("/posts/{id}")
def get_post(id: int, session: Session = Depends(get_db)):

    post = find_post(id)

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")
        
    return {"data": post}

@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, session: Session = Depends(get_db)):

    index = find_post_with(id)

    if index is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")
    
    my_posts.pop(index)

@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    index = find_post_with(id)
    
    if index is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with the id {id} not found")
    
    new_post = post.model_dump()
    new_post['id'] = id
    my_posts[index] = new_post

    return {"data": new_post}