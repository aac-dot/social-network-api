

import sys

from fastapi import FastAPI
from sqlalchemy.exc import OperationalError

from app import models
from app.auth import authenticate_user
from app.database import engine
import app.models as models
from app.routers import user, post

try:
    # Create, in the database, the models that are in models
    models.Base.metadata.create_all(bind=engine)
except OperationalError as e:
    print('Erro ao conectar no banco:', e)
    sys.exit(1)

app = FastAPI(debug=True)
app.include_router(user.router)
app.include_router(post.router)

@app.get("/token")
def authenticate():
    user = authenticate_user("SuperCoolUser101", "superhardpassword")
    if user:
        print(user)
        return {"data": "Ok"}
    
