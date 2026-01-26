from typing import Optional
from fastapi import FastAPI, Request
from fastapi import Body, Header
from pydantic import BaseModel

app = FastAPI(debug=True)

class Post(BaseModel):
    title: str
    content: str
    public: Optional[bool] = True
    rating: Optional[int] = None

my_posts = []
GENERATED_ID = 1

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/posts")
def get_posts():
    return {"data": my_posts}

@app.post("/posts")
def create_post(request: Request, post: Post):
    global GENERATED_ID

    new_post = post.model_dump()
    new_post['id'] = GENERATED_ID

    my_posts.append(new_post)
    GENERATED_ID += 1

    print(new_post)
    
    return {"data": new_post}

@app.get("/posts/{id}")
def get_post(id: int):

    for p in my_posts:
        if p['id'] == id:
            return {"data": p}
    
    return {"data": f"Post with {id} not found"}

