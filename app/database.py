from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app import models
from app.config import settings

sql_alchemy_database = f"postgresql://{settings.db_user}:{settings.db_password}@{settings.db_url}/{settings.db_name}"

# TODO - Convert to use SQLModel

# Established database connection
engine = create_engine(sql_alchemy_database)

# Create a session to interact with database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Define which schema should be use
schema = MetaData(schema=settings.db_schema)

# Use to extend all the models create
Base = declarative_base(metadata=schema)

# models.Base.metadata.create_all(bind=Engine)

# Create a session to each request and then close it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        

# Create, in the database, the schemas and the tables that are in models.
# try:
    
#     with engine.connect() as connection:
#         connection.execute(CreateSchema(settings.db_schema, if_not_exists=True))
#         connection.commit()
#     models.Base.metadata.create_all(bind=engine)
# except OperationalError as e:
#     print('Erro ao conectar no banco:', e)
#     # TODO - Do not work, the executing still persists even if the database is not running
#     sys.exit(1)