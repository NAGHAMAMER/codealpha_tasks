from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch

from src.model import AncientGreekMusicLSTM


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "ancient_greek_music_final.pt"
)

DEFAULT_HISTORICAL_DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "sequences"
    / "historical_finetune.npz"
)


@dataclass(frozen=True)
class GenerationSettings:
    event_count: int = 64
    root_midi: int = 64
    pitch_temperature: float = 0.85
    duration_temperature: float = 0.80
    step_temperature: float = 0.75
    pitch_top_k: int = 6
    duration_top_k: int = 5
    step_top_k: int = 5
    random_seed: int = 2026
    seed_index: int = 0


class MusicGenerator:
    def __init__(
        self,
        model_path: Path = DEFAULT_MODEL_PATH,
        historical_data_path: Path = (
            DEFAULT_HISTORICAL_DATA_PATH
        ),
    ) -> None:
        self.device = torch.device("cpu")

        self.model_path = Path(model_path)
        self.historical_data_path = Path(
            historical_data_path
        )

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model was not found: {self.model_path}"
            )

        if not self.historical_data_path.exists():
            raise FileNotFoundError(
                "Historical sequence data was not found: "
                f"{self.historical_data_path}"
            )

        self.checkpoint = torch.load(
            self.model_path,
            map_location=self.device,
            weights_only=False,
        )

        self.model = AncientGreekMusicLSTM.from_config(
            self.checkpoint["model_config"]
        )

        self.model.load_state_dict(
            self.checkpoint["model_state_dict"]
        )

        self.model.to(self.device)
        self.model.eval()

        self.sequence_length = int(
            self.checkpoint["model_config"][
                "sequence_length"
            ]
        )

        vocabularies = self.checkpoint["vocabularies"]

        self.pitch_values = [
            int(round(float(value)))
            for value in self._ordered_values(
                vocabularies,
                "pitch",
            )
        ]

        self.duration_values = [
            float(value)
            for value in self._ordered_values(
                vocabularies,
                "duration",
            )
        ]

        self.step_values = [
            float(value)
            for value in self._ordered_values(
                vocabularies,
                "step",
            )
        ]

        zero_step_ids = [
            index
            for index, value in enumerate(self.step_values)
            if abs(value) < 1e-8
        ]

        if len(zero_step_ids) != 1:
            raise ValueError(
                "Expected exactly one zero-step ID."
            )

        self.zero_step_id = zero_step_ids[0]

    @staticmethod
    def _ordered_values(
        vocabularies: dict[str, Any],
        feature_name: str,
    ) -> list[Any]:
        section = vocabularies[feature_name]
        entries = section.get("entries")

        if not isinstance(entries, list) or not entries:
            raise ValueError(
                f"Invalid {feature_name} vocabulary entries."
            )

        vocabulary_size = int(section["size"])
        ordered_values: list[Any] = [
            None
        ] * vocabulary_size

        for entry in entries:
            identifier = int(entry["id"])
            ordered_values[identifier] = entry["value"]

        if any(value is None for value in ordered_values):
            raise ValueError(
                f"The {feature_name} vocabulary has missing IDs."
            )

        return ordered_values

    @staticmethod
    def _validate_settings(
        settings: GenerationSettings,
    ) -> None:
        if not 8 <= settings.event_count <= 256:
            raise ValueError(
                "event_count must be between 8 and 256."
            )

        if not 36 <= settings.root_midi <= 84:
            raise ValueError(
                "root_midi must be between 36 and 84."
            )

        temperatures = [
            settings.pitch_temperature,
            settings.duration_temperature,
            settings.step_temperature,
        ]

        if any(
            temperature <= 0
            for temperature in temperatures
        ):
            raise ValueError(
                "Temperatures must be greater than zero."
            )

        top_k_values = [
            settings.pitch_top_k,
            settings.duration_top_k,
            settings.step_top_k,
        ]

        if any(top_k <= 0 for top_k in top_k_values):
            raise ValueError(
                "top_k values must be greater than zero."
            )

        if settings.seed_index < 0:
            raise ValueError(
                "seed_index cannot be negative."
            )

    def _load_seed(
        self,
        seed_index: int,
    ) -> dict[str, list[int]]:
        with np.load(self.historical_data_path) as data:
            sample_count = len(data["x_pitch"])

            if seed_index >= sample_count:
                raise ValueError(
                    f"seed_index must be smaller than "
                    f"{sample_count}."
                )

            return {
                "pitch": (
                    data["x_pitch"][seed_index]
                    .astype(np.int64)
                    .tolist()
                ),
                "duration": (
                    data["x_duration"][seed_index]
                    .astype(np.int64)
                    .tolist()
                ),
                "step": (
                    data["x_step"][seed_index]
                    .astype(np.int64)
                    .tolist()
                ),
            }

    @staticmethod
    def _sample_from_logits(
        logits: torch.Tensor,
        generator: torch.Generator,
        temperature: float,
        top_k: int,
        forbidden_ids: set[int] | None = None,
    ) -> int:
        scores = logits.squeeze(0).detach().cpu().clone()

        if forbidden_ids:
            for forbidden_id in forbidden_ids:
                scores[forbidden_id] = float("-inf")

        scores = scores / temperature

        effective_top_k = min(
            top_k,
            scores.numel(),
        )

        top_scores, top_indices = torch.topk(
            scores,
            k=effective_top_k,
        )

        probabilities = torch.softmax(
            top_scores,
            dim=0,
        )

        sampled_position = torch.multinomial(
            probabilities,
            num_samples=1,
            generator=generator,
        )

        return int(
            top_indices[sampled_position].item()
        )

    def generate(
        self,
        settings: GenerationSettings,
    ) -> list[dict[str, int | float]]:
        self._validate_settings(settings)

        contexts = self._load_seed(
            settings.seed_index
        )

        random_generator = torch.Generator(
            device="cpu"
        )
        random_generator.manual_seed(
            settings.random_seed
        )

        generated_events: list[
            dict[str, int | float]
        ] = []

        with torch.inference_mode():
            for _ in range(settings.event_count):
                inputs = {
                    feature: torch.tensor(
                        [
                            values[
                                -self.sequence_length:
                            ]
                        ],
                        dtype=torch.long,
                        device=self.device,
                    )
                    for feature, values in contexts.items()
                }

                outputs = self.model(
                    pitch=inputs["pitch"],
                    duration=inputs["duration"],
                    step=inputs["step"],
                )

                next_pitch_id = self._sample_from_logits(
                    outputs["pitch"],
                    random_generator,
                    settings.pitch_temperature,
                    settings.pitch_top_k,
                )

                next_duration_id = (
                    self._sample_from_logits(
                        outputs["duration"],
                        random_generator,
                        settings.duration_temperature,
                        settings.duration_top_k,
                    )
                )

                next_step_id = self._sample_from_logits(
                    outputs["step"],
                    random_generator,
                    settings.step_temperature,
                    settings.step_top_k,
                    forbidden_ids={self.zero_step_id},
                )

                contexts["pitch"].append(next_pitch_id)
                contexts["duration"].append(
                    next_duration_id
                )
                contexts["step"].append(next_step_id)

                relative_pitch = self.pitch_values[
                    next_pitch_id
                ]

                absolute_midi = max(
                    21,
                    min(
                        108,
                        settings.root_midi
                        + relative_pitch,
                    ),
                )

                generated_events.append({
                    "relative_pitch": relative_pitch,
                    "absolute_midi": absolute_midi,
                    "duration": self.duration_values[
                        next_duration_id
                    ],
                    "step": self.step_values[
                        next_step_id
                    ],
                })

        return generated_events


def main() -> None:
    generator = MusicGenerator()

    settings = GenerationSettings()

    events = generator.generate(settings)

    print(f"Generated events: {len(events)}")
    print()

    for index, event in enumerate(
        events[:15],
        start=1,
    ):
        print(
            f"{index:02d} | "
            f"relative_pitch="
            f"{event['relative_pitch']:3d} | "
            f"MIDI={event['absolute_midi']:3d} | "
            f"duration={event['duration']:6.4f} | "
            f"step={event['step']:6.4f}"
        )


if __name__ == "__main__":
    main()