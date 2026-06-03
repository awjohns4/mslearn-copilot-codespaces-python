from os.path import dirname, abspath, join
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from webapp.routers import token, user

current_dir = dirname(abspath(__file__))
static_path = join(current_dir, "static")

app = FastAPI()
app.mount("/ui", StaticFiles(directory=static_path), name="ui")

app.include_router(token.router)
app.include_router(user.router)


@app.get('/')
def root():
    html_path = join(static_path, "index.html")
    return FileResponse(html_path)
