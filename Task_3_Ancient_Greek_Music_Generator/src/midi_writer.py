from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Sequence

from music21 import (
    instrument,
    metadata,
    meter,
    note,
    stream,
    tempo,
)


MusicalEvent = dict[str, int | float]


def validate_events(
    events: Sequence[MusicalEvent],
) -> None:
    if not events:
        raise ValueError(
            "At least one musical event is required."
        )

    required_fields = {
        "relative_pitch",
        "absolute_midi",
        "duration",
        "step",
    }

    for index, event in enumerate(events):
        missing_fields = required_fields - event.keys()

        if missing_fields:
            raise ValueError(
                f"Event {index} is missing fields: "
                f"{sorted(missing_fields)}"
            )

        midi_value = int(event["absolute_midi"])
        duration = float(event["duration"])
        step = float(event["step"])

        if not 21 <= midi_value <= 108:
            raise ValueError(
                f"Event {index} has an invalid MIDI pitch."
            )

        if duration <= 0:
            raise ValueError(
                f"Event {index} has a non-positive duration."
            )

        if step <= 0:
            raise ValueError(
                f"Event {index} has a non-positive step."
            )


def write_midi(
    events: Sequence[MusicalEvent],
    output_path: str | Path,
    tempo_bpm: int = 84,
) -> Path:
    validate_events(events)

    if not 40 <= tempo_bpm <= 200:
        raise ValueError(
            "tempo_bpm must be between 40 and 200."
        )

    destination = Path(output_path)
    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    score = stream.Score()
    score.metadata = metadata.Metadata()
    score.metadata.title = (
        "Ancient Greek-Inspired AI Melody"
    )
    score.metadata.composer = "AncientGreekMusicLSTM"

    melody_part = stream.Part()
    melody_part.partName = "Generated Harp Melody"

    melody_part.insert(0, instrument.Harp())
    melody_part.insert(
        0,
        tempo.MetronomeMark(number=tempo_bpm),
    )
    melody_part.insert(0, meter.TimeSignature("4/4"))

    current_offset = 0.0

    for index, event in enumerate(events):
        if index > 0:
            current_offset += float(event["step"])

        duration = float(event["duration"])

        # Keep the exported line monophonic. A generated note may
        # otherwise extend beyond the next onset and cause MIDI
        # readers to split overlapping repetitions of the same pitch.
        if index < len(events) - 1:
            next_step = float(events[index + 1]["step"])
            duration = min(duration, next_step)

        generated_note = note.Note(
            int(event["absolute_midi"])
        )
        generated_note.quarterLength = max(0.125, duration)

        melody_part.insert(
            current_offset,
            generated_note,
        )

    score.insert(0, melody_part)
    score.write("midi", fp=str(destination))

    return destination


def write_generation_json(
    events: Sequence[MusicalEvent],
    output_path: str | Path,
    generation_settings: dict[str, Any],
) -> Path:
    validate_events(events)

    destination = Path(output_path)
    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    payload = {
        "model": "AncientGreekMusicLSTM",
        "description": (
            "Ancient Greek-inspired generated melody"
        ),
        "event_count": len(events),
        "generation_settings": generation_settings,
        "events": list(events),
    }

    with destination.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            payload,
            file,
            indent=2,
            ensure_ascii=False,
        )

    return destination
