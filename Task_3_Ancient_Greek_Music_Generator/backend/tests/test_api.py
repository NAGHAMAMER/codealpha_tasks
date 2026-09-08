from __future__ import annotations

from fastapi.testclient import TestClient

import backend.main as main_module
from backend.schemas import GenerationResponse


class FakeMusicService:
    def __init__(self) -> None:
        self.generator = object()

    def generate(self, request) -> GenerationResponse:
        events = [
            {
                "relative_pitch": 0,
                "absolute_midi": request.root_midi,
                "duration": 0.5,
                "step": 0.5,
            }
            for _ in range(request.event_count)
        ]

        return GenerationResponse(
            generation_id=(
                "1234567890abcdef1234567890abcdef"
            ),
            event_count=request.event_count,
            tempo_bpm=request.tempo_bpm,
            creativity=request.creativity,
            random_seed=request.random_seed,
            historical_seed_index=(
                request.historical_seed_index
            ),
            model_stage="historical_finetuning",
            midi_url=(
                "/api/generations/"
                "1234567890abcdef1234567890abcdef/"
                "midi"
            ),
            json_url=(
                "/api/generations/"
                "1234567890abcdef1234567890abcdef/"
                "json"
            ),
            events=events,
        )


def create_client(monkeypatch) -> TestClient:
    fake_service = FakeMusicService()

    monkeypatch.setattr(
        main_module,
        "MusicGenerationService",
        lambda: fake_service,
    )

    return TestClient(main_module.app)


def test_home(monkeypatch) -> None:
    with create_client(monkeypatch) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health(monkeypatch) -> None:
    with create_client(monkeypatch) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "model_loaded": True,
    }


def test_generate_melody(monkeypatch) -> None:
    payload = {
        "event_count": 32,
        "root_midi": 64,
        "tempo_bpm": 84,
        "creativity": 0.85,
        "random_seed": 2026,
        "historical_seed_index": 0,
    }

    with create_client(monkeypatch) as client:
        response = client.post(
            "/api/generations",
            json=payload,
        )

    assert response.status_code == 201

    body = response.json()

    assert body["event_count"] == 32
    assert body["tempo_bpm"] == 84
    assert body["model_stage"] == (
        "historical_finetuning"
    )
    assert len(body["events"]) == 32
    assert body["events"][0]["absolute_midi"] == 64


def test_rejects_invalid_event_count(
    monkeypatch,
) -> None:
    with create_client(monkeypatch) as client:
        response = client.post(
            "/api/generations",
            json={
                "event_count": 2,
                "root_midi": 64,
                "tempo_bpm": 84,
                "creativity": 0.85,
                "random_seed": 2026,
                "historical_seed_index": 0,
            },
        )

    assert response.status_code == 422