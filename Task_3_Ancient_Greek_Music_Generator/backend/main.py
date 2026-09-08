from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from backend.routes import router
from backend.schemas import HealthResponse
from backend.services.music_service import (
    MusicGenerationService,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.music_service = MusicGenerationService()
    yield


app = FastAPI(
    title="Echoes of Hellas API",
    description=(
        "Generate Ancient Greek-inspired MIDI melodies "
        "with a fine-tuned multi-head LSTM model."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(router)


@app.get("/")
def home() -> dict[str, str]:
    return {
        "message": "Echoes of Hellas API is running.",
        "status": "ok",
    }


@app.get(
    "/health",
    response_model=HealthResponse,
)
def health(request: Request) -> HealthResponse:
    service = request.app.state.music_service

    return HealthResponse(
        status="ok",
        model_loaded=service.generator is not None,
    )