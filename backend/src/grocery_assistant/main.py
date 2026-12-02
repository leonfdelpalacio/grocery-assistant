from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from grocery_assistant import __version__
from grocery_assistant.config import settings
from grocery_assistant.db import init_db
from grocery_assistant.pantry.router import router as pantry_router


def require_token(authorization: str = Header(default="")) -> None:
    if settings.api_token and authorization != f"Bearer {settings.api_token}":
        raise HTTPException(status_code=401, detail="Invalid token")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Grocery Assistant", version=__version__, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


app.include_router(pantry_router, prefix="/api/pantry", dependencies=[Depends(require_token)])
