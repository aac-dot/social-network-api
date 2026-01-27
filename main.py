from typing import Optional
from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi import Body, Header
from pydantic import BaseModel

import requests

app = FastAPI(debug=True)

class Post(BaseModel):
    title: str
    content: str
    public: Optional[bool] = True
    rating: Optional[int] = None

def find_post(id: int) -> Post:
    for p in my_posts:
        if p['id'] == id:
            return {"data": p}
        
    return None

my_posts = []
GENERATED_ID = 1

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/posts")
def get_posts():
    return {"data": my_posts}

@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_post(request: Request, response: Response, post: Post):
    global GENERATED_ID

    new_post = post.model_dump()
    new_post['id'] = GENERATED_ID

    my_posts.append(new_post)
    GENERATED_ID += 1

    print(new_post)

    return {"data": new_post}

@app.get("/posts/{id}")
def get_post(id: int):

    post = find_post(id)

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")
        
    return {"data": post}

