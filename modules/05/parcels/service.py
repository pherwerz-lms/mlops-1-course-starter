"""The service: uv run uvicorn parcels.service:app --port 8000"""

import datetime as dt
from contextlib import asynccontextmanager
from typing import Annotated, Literal

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from parcels.champion import load_champion
from parcels.log import save


class Parcel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    parcel_id: Annotated[str, Field(min_length=1, max_length=40)]
    booked_at: dt.datetime
    city: Annotated[str, Field(min_length=1, max_length=40)]
    service: Literal["standard", "express"]
    vehicle: Literal["bike", "van", "truck"]
    distance_km: Annotated[float, Field(gt=0, le=2000)]
    weight_kg: Annotated[float, Field(gt=0, le=200)]
    depot_queue: Annotated[int, Field(ge=0, le=1000)]


class Answer(BaseModel):
    parcel_id: str
    late: bool
    chance: float
    model_version: str


@asynccontextmanager
async def lifespan(app):
    app.state.champion = load_champion()
    yield


app = FastAPI(title="Late parcels", lifespan=lifespan)


@app.get("/health")
def health():
    if app.state.champion is None:
        raise HTTPException(503, "no champion in the registry")
    return {"status": "ok", "model_version": app.state.champion.version}


@app.post("/predict")
def predict(parcel: Parcel) -> Answer:
    champion = app.state.champion
    if champion is None:
        raise HTTPException(503, "no champion in the registry")
    row = pd.DataFrame([{**parcel.model_dump(), "booked_at": parcel.booked_at.strftime("%Y-%m-%dT%H:%M")}])
    chance, late = champion.predict(row)
    save(row, chance, late, champion.version, "service")
    return Answer(parcel_id=parcel.parcel_id, late=bool(late[0]), chance=round(float(chance[0]), 3), model_version=champion.version)
