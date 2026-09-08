from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from uuid import UUID, uuid4

from backend.schemas import (
    GenerationRequest,
    GenerationResponse,
)
from src.generation import (
    GenerationSettings,
    MusicGenerator,
)
from src.midi_writer import (
    write_generation_json,
    write_midi,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
API_OUTPUT_DIRECTORY = PROJECT_ROOT / "outputs" / "api"


class MusicGenerationService:
    def __init__(self) -> None:
        API_OUTPUT_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.generator = MusicGenerator()

    @property
    def model_stage(self) -> str:
        return str(
            self.generator.checkpoint["stage"]
        )

    def generate(
        self,
        request: GenerationRequest,
    ) -> GenerationResponse:
        creativity = request.creativity

        settings = GenerationSettings(
            event_count=request.event_count,
            root_midi=request.root_midi,
            pitch_temperature=creativity,
            duration_temperature=max(
                0.40,
                creativity - 0.05,
            ),
            step_temperature=max(
                0.40,
                creativity - 0.10,
            ),
            pitch_top_k=6,
            duration_top_k=5,
            step_top_k=5,
            random_seed=request.random_seed,
            seed_index=request.historical_seed_index,
        )

        events = self.generator.generate(settings)

        generation_id = uuid4().hex

        midi_path = (
            API_OUTPUT_DIRECTORY
            / f"{generation_id}.mid"
        )

        json_path = (
            API_OUTPUT_DIRECTORY
            / f"{generation_id}.json"
        )

        write_midi(
            events=events,
            output_path=midi_path,
            tempo_bpm=request.tempo_bpm,
        )

        metadata = asdict(settings)
        metadata["tempo_bpm"] = request.tempo_bpm
        metadata["model_stage"] = self.model_stage

        write_generation_json(
            events=events,
            output_path=json_path,
            generation_settings=metadata,
        )

        return GenerationResponse(
            generation_id=generation_id,
            event_count=len(events),
            tempo_bpm=request.tempo_bpm,
            creativity=request.creativity,
            random_seed=request.random_seed,
            historical_seed_index=(
                request.historical_seed_index
            ),
            model_stage=self.model_stage,
            midi_url=(
                f"/api/generations/"
                f"{generation_id}/midi"
            ),
            json_url=(
                f"/api/generations/"
                f"{generation_id}/json"
            ),
            events=events,
        )

    @staticmethod
    def get_output_file(
        generation_id: UUID,
        file_type: str,
    ) -> Path:
        extensions = {
            "midi": ".mid",
            "json": ".json",
        }

        if file_type not in extensions:
            raise ValueError(
                f"Unsupported file type: {file_type}"
            )

        return (
            API_OUTPUT_DIRECTORY
            / f"{generation_id.hex}"
            f"{extensions[file_type]}"
        )