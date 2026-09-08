import json
from pathlib import Path

import numpy as np
from music21 import instrument, note, stream, tempo


PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = (
    PROJECT_DIR
    / "data"
    / "processed"
)

SEQUENCES_PATH = (
    PROCESSED_DIR
    / "sequences"
    / "pretrain_train.npz"
)

VOCABULARY_PATH = (
    PROCESSED_DIR
    / "vocabularies.json"
)

CORPUS_PATH = (
    PROCESSED_DIR
    / "model_corpus.json"
)

OUTPUT_PATH = (
    PROJECT_DIR
    / "outputs"
    / "decoded_training_sample.mid"
)

SAMPLE_INDEX = 0


def load_json(path):
    if not path.is_file():
        raise FileNotFoundError(
            f"Required file was not found: {path}"
        )

    with path.open(
        "r",
        encoding="utf-8",
    ) as input_file:
        return json.load(input_file)


def create_id_to_value(section):
    return {
        entry["id"]: entry["value"]
        for entry in section["entries"]
    }


def decode_sample(
    sequences,
    pitch_values,
    duration_values,
    step_values,
):
    pitch_ids = list(
        sequences["x_pitch"][SAMPLE_INDEX]
    )

    duration_ids = list(
        sequences["x_duration"][SAMPLE_INDEX]
    )

    step_ids = list(
        sequences["x_step"][SAMPLE_INDEX]
    )

    pitch_ids.append(
        int(sequences["y_pitch"][SAMPLE_INDEX])
    )

    duration_ids.append(
        int(
            sequences["y_duration"][
                SAMPLE_INDEX
            ]
        )
    )

    step_ids.append(
        int(sequences["y_step"][SAMPLE_INDEX])
    )

    events = []

    for index, (
        pitch_id,
        duration_id,
        step_id,
    ) in enumerate(
        zip(
            pitch_ids,
            duration_ids,
            step_ids,
        )
    ):
        events.append(
            {
                "index": index,
                "relative_pitch": pitch_values[
                    int(pitch_id)
                ],
                "duration": duration_values[
                    int(duration_id)
                ],
                "step_from_previous": step_values[
                    int(step_id)
                ],
            }
        )

    return events


def find_piece(corpus, piece_id):
    matches = [
        piece
        for piece in corpus["pieces"]
        if piece["id"] == piece_id
    ]

    if len(matches) != 1:
        raise ValueError(
            f"Expected one piece with ID "
            f"{piece_id}, found {len(matches)}."
        )

    return matches[0]


def verify_against_original(
    decoded_events,
    original_piece,
):
    original_events = original_piece["events"][
        :len(decoded_events)
    ]

    if len(original_events) != len(decoded_events):
        raise ValueError(
            "The original piece is shorter than "
            "the decoded sample."
        )

    for index, (
        decoded,
        original,
    ) in enumerate(
        zip(decoded_events, original_events)
    ):
        expected = {
            "relative_pitch": original[
                "relative_pitch"
            ],
            "duration": original["duration"],
            "step_from_previous": original[
                "step_from_previous"
            ],
        }

        actual = {
            "relative_pitch": decoded[
                "relative_pitch"
            ],
            "duration": decoded["duration"],
            "step_from_previous": decoded[
                "step_from_previous"
            ],
        }

        if actual != expected:
            raise ValueError(
                f"Round-trip mismatch at event "
                f"{index}: expected {expected}, "
                f"received {actual}."
            )


def events_to_midi(
    events,
    root_midi,
    output_path,
):
    melody = stream.Stream()
    melody.append(instrument.Harp())
    melody.append(
        tempo.MetronomeMark(number=80)
    )

    current_offset = 0.0

    for index, event in enumerate(events):
        if index > 0:
            current_offset += float(
                event["step_from_previous"]
            )

        midi_number = (
            root_midi
            + int(event["relative_pitch"])
        )

        musical_note = note.Note(midi_number)

        musical_note.quarterLength = float(
            event["duration"]
        )

        melody.insert(
            current_offset,
            musical_note,
        )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    melody.write(
        "midi",
        fp=output_path,
    )


def main():
    vocabulary = load_json(
        VOCABULARY_PATH
    )

    corpus = load_json(CORPUS_PATH)

    sequences = np.load(
        SEQUENCES_PATH,
        allow_pickle=False,
    )

    pitch_values = create_id_to_value(
        vocabulary["pitch"]
    )

    duration_values = create_id_to_value(
        vocabulary["duration"]
    )

    step_values = create_id_to_value(
        vocabulary["step"]
    )

    piece_id = str(
        sequences["piece_ids"][SAMPLE_INDEX]
    )

    original_piece = find_piece(
        corpus,
        piece_id,
    )

    decoded_events = decode_sample(
        sequences,
        pitch_values,
        duration_values,
        step_values,
    )

    verify_against_original(
        decoded_events,
        original_piece,
    )

    events_to_midi(
        decoded_events,
        original_piece["root_midi"],
        OUTPUT_PATH,
    )

    print(f"Sample index: {SAMPLE_INDEX}")
    print(f"Source piece: {piece_id}")
    print(
        f"Decoded events: "
        f"{len(decoded_events)}"
    )
    print("Round-trip verification: PASSED")
    print()
    print("Decoded events:")

    for event in decoded_events:
        absolute_midi = (
            original_piece["root_midi"]
            + event["relative_pitch"]
        )

        print(
            f"{event['index']:02d} | "
            f"relative_pitch="
            f"{event['relative_pitch']:>3} | "
            f"absolute_midi="
            f"{absolute_midi:>3} | "
            f"duration="
            f"{event['duration']:>6} | "
            f"step="
            f"{event['step_from_previous']:>6}"
        )

    print()
    print(f"Saved MIDI to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()