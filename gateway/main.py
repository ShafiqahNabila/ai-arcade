from fastapi import Depends, FastAPI, Request, Response

import accounts
import limits
import proxy
import results
import security
from db import SessionLocal

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def client_ip(request: Request):
    raise NotImplementedError


@app.get("/api/health")
async def health():
    raise NotImplementedError


@app.post("/api/auth/register")
async def register(request: Request, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/auth/login")
async def login(request: Request, response: Response, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/auth/refresh")
async def refresh(request: Request, response: Response, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/auth/logout")
async def logout(request: Request, response: Response, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/auth/logout-everywhere")
async def logout_everywhere(request: Request, response: Response, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/auth/forgot")
async def forgot(request: Request, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/auth/reset")
async def reset(request: Request, db=Depends(get_db)):
    raise NotImplementedError


@app.get("/api/me")
async def me(request: Request, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/me/password")
async def change_password(request: Request, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/me/username")
async def change_username(request: Request, db=Depends(get_db)):
    raise NotImplementedError


@app.post("/api/me/delete")
async def delete_account(request: Request, response: Response, db=Depends(get_db)):
    raise NotImplementedError


@app.api_route("/api/games/{game}/{path:path}", methods=["GET", "POST"])
async def game_call(game: str, path: str, request: Request, db=Depends(get_db)):
    raise NotImplementedError


@app.get("/api/leaderboard/{game}")
async def leaderboard(game: str, request: Request, db=Depends(get_db)):
    raise NotImplementedError
