### About the project ###
A social network api developed using the fastapi library


### How to run? ###
fastapi dev main.py

main.py = The file that have the routers. It can take any name besides main.py, just be clear that the file should be pass to the command.

### Alternative ##
uvicorn app.main:app --reload
uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
