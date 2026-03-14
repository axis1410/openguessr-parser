from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from pydantic import BaseModel

from config import CORS_ORIGINS
from db import get as db_get, store as db_store, wait_for_db
from parser import extract_all


@asynccontextmanager
async def lifespan(app: FastAPI):
    wait_for_db()
    yield


app = FastAPI(lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=500)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ParseResponse(BaseModel):
    coords: tuple[float, float] | None
    city: str
    state: str
    country: str
    country_code: str
    url: str | None
    embed_url: str | None


class HealthResponse(BaseModel):
    status: str
    version: str


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", version="0.1.0")


@app.post("/parse", response_model=ParseResponse)
async def parse(request: Request) -> ParseResponse:
    try:
        data = await request.json()
        cached = db_get(data)
        if cached:
            return ParseResponse(
                coords=cached["coords"],
                city=cached["city"],
                state=cached["state"],
                country=cached["country"],
                country_code=cached["country_code"],
                url=cached["url"],
                embed_url=cached["embed_url"],
            )
        out = extract_all(data)
        db_store(data, out)
        return ParseResponse(
            coords=out["coords"],
            city=out["city"],
            state=out["state"],
            country=out["country"],
            country_code=out["country_code"],
            url=out["url"],
            embed_url=out["embed_url"],
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
