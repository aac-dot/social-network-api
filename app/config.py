import os
from dotenv import load_dotenv

load_dotenv()

db_user = os.getenv('db_user')
db_password = os.getenv('db_password')
db_url = os.getenv('db_url')
db_port = os.getenv('db_port', 5432)
db_name = os.getenv('db_name')
db_schema = os.getenv('db_schema')

# For the token
secret_key = os.getenv("SECRET_KEY")
