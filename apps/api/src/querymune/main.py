from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Querymune", version="0.1.0")


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


@app.get("/api/v1/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse()
