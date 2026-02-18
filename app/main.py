

import sys

from fastapi import FastAPI
from sqlalchemy.exc import OperationalError
from sqlalchemy.schema import CreateSchema

from app import config, models
from app.routers.auth import authenticate_user
from app.database import engine
import app.models as models
from app.routers import user, post, auth

# Create, in the database, the schemas and the tables that are in models.
try:
    
    with engine.connect() as connection:
        connection.execute(CreateSchema(config.db_schema, if_not_exists=True))
        connection.commit()
    models.Base.metadata.create_all(bind=engine)
except OperationalError as e:
    print('Erro ao conectar no banco:', e)
    # TODO - Do not work, the executing still persists even if the database is not running
    sys.exit(1)

app = FastAPI(debug=True)

app.include_router(user.router)
app.include_router(post.router)
app.include_router(auth.router)

@app.get("/token")
def authenticate():
    user = authenticate_user("SuperCoolUser101", "superhardpassword")
    if user:
        print(user)
        return {"data": "Ok"}
    
