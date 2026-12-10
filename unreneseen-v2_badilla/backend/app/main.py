"""Unreneseen API + website.

Run from the backend folder:  uvicorn app.main:app --reload
Website:  http://127.0.0.1:8000/      API docs:  /docs  and  /redoc
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import create_db
from .routers import auth, posts, users

ROOT = Path(__file__).resolve().parents[2]  # the project folder (index.html lives here)

DESCRIPTION = """
Backend for **Unreneseen**, a social network prototype that does not track people.

### How security works
* **Authentication** (who are you?): `POST /api/auth/login` returns a **JWT**. Send it as
  `Authorization: Bearer <token>` on every other request.
* **Authorization** (what can you do?):
  * every `/api/posts` and `/api/users/me` route needs a valid token (401 if not),
  * you can only delete **your own** posts (403 otherwise),
  * `/api/admin/*` and deleting other people's posts are for the `admin` role only.

Click **Authorize** below to try the protected routes.
"""

tags = [
    {"name": "Authentication", "description": "Sign up and log in (get a JWT)."},
    {"name": "Users", "description": "My profile and my account."},
    {"name": "Posts", "description": "Feed, posting, deleting and liking."},
    {"name": "Admin", "description": "Admin role only."},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db()
    yield


app = FastAPI(title="Unreneseen API", version="3.0.0", description=DESCRIPTION,
              openapi_tags=tags, lifespan=lifespan)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)


# Serve the frontend. Only these folders are public (not backend/ or the database).
@app.get("/", include_in_schema=False)
@app.get("/index.html", include_in_schema=False)
def home():
    return FileResponse(ROOT / "index.html")


for folder in ("pages", "src", "assets"):
    app.mount(f"/{folder}", StaticFiles(directory=ROOT / folder), name=folder)
