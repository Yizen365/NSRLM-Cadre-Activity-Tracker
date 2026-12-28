from typing import Annotated

from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from psycopg import AsyncConnection, OperationalError

from app.core.auth_admin import create_auth_admin
from app.core.config import get_settings
from app.db.pool import open_pool, close_pool
from app.api.v1.router import router
from app.schemas.villages import VillageResponse
from app.services.villages import get_village
from app.db.dependencies import get_db

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.auth_admin = await create_auth_admin()
    await open_pool()

    yield

    await close_pool()


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)

app.include_router(router, prefix="/api/v1")


@app.exception_handler(OperationalError)
async def database_unavailable(request: Request, exc: OperationalError):
    return JSONResponse({"detail": "Service temporarily unavailable"}, status_code=503)


@app.get("/")
async def home():
    return {"message": "Hello beautiful!"}

@app.get("/{village_id}", response_model=VillageResponse)
async def retrieve_cadre(village_id: str, conn: Annotated[AsyncConnection, Depends(get_db)]):

    village = await get_village(conn, village_id)

    if not village:
        raise HTTPException(404, "village not found")

    return village

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
    }