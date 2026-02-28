from fastapi import FastAPI

from app import models
from app.routers import user, post, auth, vote
from app.database import engine

# Create the tables found in models
models.Base.metadata.create_all(bind=engine)

app = FastAPI(debug=True)

app.include_router(user.router)
app.include_router(post.router)
app.include_router(auth.router)
app.include_router(vote.router)