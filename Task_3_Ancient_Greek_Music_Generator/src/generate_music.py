from __future__ import annotations

import argparse
from dataclasses import asdict
from pathlib import Path

from src.generation import (
    GenerationSettings,
    MusicGenerator,
)
from src.midi_writer import (
    write_generation_json,
    write_midi,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIRECTORY = PROJECT_ROOT / "outputs"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate an Ancient Greek-inspired melody "
            "using the trained LSTM model."
        )
    )
    parser.add_argument(
        "--events",
        type=int,
        default=64,
        help="Number of events to generate.",
    )
    parser.add_argument(
        "--root-midi",
        type=int,
        default=64,
        help="Root MIDI pitch used for reconstruction.",
    )
    parser.add_argument(
        "--tempo",
        type=int,
        default=84,
        help="Output tempo in beats per minute.",
    )
    parser.add_argument(
        "--random-seed",
        type=int,
        default=2026,
        help="Random seed for reproducible generation.",
    )
    parser.add_argument(
        "--seed-index",
        type=int,
        default=0,
        help="Historical sequence used as initial context.",
    )
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()

    settings = GenerationSettings(
        event_count=arguments.events,
        root_midi=arguments.root_midi,
        random_seed=arguments.random_seed,
        seed_index=arguments.seed_index,
    )

    print("Loading final model...")
    generator = MusicGenerator()

    print("Generating musical events...")
    events = generator.generate(settings)

    midi_path = OUTPUT_DIRECTORY / "generated_melody.mid"
    json_path = OUTPUT_DIRECTORY / "generated_melody.json"

    midi_path = write_midi(
        events=events,
        output_path=midi_path,
        tempo_bpm=arguments.tempo,
    )

    generation_metadata = asdict(settings)
    generation_metadata["tempo_bpm"] = arguments.tempo
    generation_metadata["model_stage"] = (
        generator.checkpoint["stage"]
    )

    json_path = write_generation_json(
        events=events,
        output_path=json_path,
        generation_settings=generation_metadata,
    )

    print()
    print("Generation completed successfully.")
    print("Model stage:", generator.checkpoint["stage"])
    print("Generated events:", len(events))
    print("MIDI file:", midi_path)
    print("JSON file:", json_path)

    print("\nFirst generated events:")

    for index, event in enumerate(events[:10], start=1):
        print(
            f"{index:02d} | "
            f"MIDI={event['absolute_midi']:3d} | "
            f"relative={event['relative_pitch']:3d} | "
            f"duration={event['duration']:6.4f} | "
            f"step={event['step']:6.4f}"
        )


if __name__ == "__main__":
    main()
