from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from db import get as db_get, store as db_store
from parser import extract_all

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173"],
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
