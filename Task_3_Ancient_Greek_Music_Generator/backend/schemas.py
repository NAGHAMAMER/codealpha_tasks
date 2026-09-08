from __future__ import annotations

from pydantic import BaseModel, Field


class GenerationRequest(BaseModel):
    event_count: int = Field(
        default=64,
        ge=16,
        le=256,
        description="Number of musical events to generate.",
    )

    root_midi: int = Field(
        default=64,
        ge=48,
        le=72,
        description="Root MIDI note used for reconstruction.",
    )

    tempo_bpm: int = Field(
        default=84,
        ge=40,
        le=200,
        description="Playback tempo in beats per minute.",
    )

    creativity: float = Field(
        default=0.85,
        ge=0.40,
        le=1.30,
        description="Sampling temperature controlling variation.",
    )

    random_seed: int = Field(
        default=2026,
        ge=0,
        le=2_147_483_647,
        description="Seed used for reproducible generation.",
    )

    historical_seed_index: int = Field(
        default=0,
        ge=0,
        le=98,
        description="Historical context window index.",
    )


class MusicalEventResponse(BaseModel):
    relative_pitch: int
    absolute_midi: int
    duration: float
    step: float


class GenerationResponse(BaseModel):
    generation_id: str
    event_count: int
    tempo_bpm: int
    creativity: float
    random_seed: int
    historical_seed_index: int
    model_stage: str
    midi_url: str
    json_url: str
    events: list[MusicalEventResponse]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool