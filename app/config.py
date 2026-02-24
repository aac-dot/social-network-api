import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    db_user: str = os.getenv('db_user')
    db_password: str = os.getenv('db_password')
    db_url: str = os.getenv('db_url')
    db_port: int = os.getenv('db_port', 5432)
    db_name: str = os.getenv('db_name')
    db_schema: str = os.getenv('db_schema')

    # For the token
    secret_key: str = os.getenv("SECRET_KEY")
    
    # Load the .env file find locally
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()