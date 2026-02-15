from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app import config

sql_alchemy_database = f"postgresql://{config.db_user}:{config.db_password}@{config.db_url}/{config.db_name}"

# TODO - Convert to use SQLModel

# Established database connection
engine = create_engine(sql_alchemy_database)

# Create a session to interact with database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Define which schema should be use
schema = MetaData(schema='fastapi')

# Use to extend all the models create
Base = declarative_base(metadata=schema)

# Create a session to each request and then close it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()