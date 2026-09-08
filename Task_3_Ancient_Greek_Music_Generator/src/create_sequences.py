import json
from pathlib import Path

import numpy as np


PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = (
    PROJECT_DIR
    / "data"
    / "processed"
)

CORPUS_PATH = (
    PROCESSED_DIR
    / "model_corpus.json"
)

VOCABULARY_PATH = (
    PROCESSED_DIR
    / "vocabularies.json"
)

SPLITS_PATH = (
    PROCESSED_DIR
    / "splits.json"
)

SEQUENCES_DIR = (
    PROCESSED_DIR
    / "sequences"
)

INFO_PATH = (
    SEQUENCES_DIR
    / "sequence_info.json"
)

SEQUENCE_LENGTH = 24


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


def create_value_to_id(section):
    return {
        entry["value"]: entry["id"]
        for entry in section["entries"]
    }


def encode_event(
    event,
    pitch_to_id,
    duration_to_id,
    step_to_id,
):
    try:
        return (
            pitch_to_id[
                event["relative_pitch"]
            ],
            duration_to_id[
                event["duration"]
            ],
            step_to_id[
                event["step_from_previous"]
            ],
        )

    except KeyError as error:
        raise ValueError(
            "An event contains a value that is "
            "missing from the vocabulary: "
            f"{error}"
        ) from error


def build_sequences(
    piece_ids,
    pieces_by_id,
    pitch_to_id,
    duration_to_id,
    step_to_id,
):
    x_pitch = []
    x_duration = []
    x_step = []

    y_pitch = []
    y_duration = []
    y_step = []

    source_piece_ids = []

    for piece_id in piece_ids:
        if piece_id not in pieces_by_id:
            raise ValueError(
                f"Unknown piece ID: {piece_id}"
            )

        piece = pieces_by_id[piece_id]

        encoded_events = [
            encode_event(
                event,
                pitch_to_id,
                duration_to_id,
                step_to_id,
            )
            for event in piece["events"]
        ]

        window_count = (
            len(encoded_events)
            - SEQUENCE_LENGTH
        )

        if window_count <= 0:
            raise ValueError(
                f"Piece {piece_id} is too short "
                f"for sequence length "
                f"{SEQUENCE_LENGTH}."
            )

        for start_index in range(window_count):
            end_index = (
                start_index
                + SEQUENCE_LENGTH
            )

            input_window = encoded_events[
                start_index:end_index
            ]

            target_event = encoded_events[
                end_index
            ]

            x_pitch.append(
                [
                    event[0]
                    for event in input_window
                ]
            )

            x_duration.append(
                [
                    event[1]
                    for event in input_window
                ]
            )

            x_step.append(
                [
                    event[2]
                    for event in input_window
                ]
            )

            y_pitch.append(target_event[0])
            y_duration.append(target_event[1])
            y_step.append(target_event[2])

            source_piece_ids.append(piece_id)

    return {
        "x_pitch": np.asarray(
            x_pitch,
            dtype=np.int64,
        ),
        "x_duration": np.asarray(
            x_duration,
            dtype=np.int64,
        ),
        "x_step": np.asarray(
            x_step,
            dtype=np.int64,
        ),
        "y_pitch": np.asarray(
            y_pitch,
            dtype=np.int64,
        ),
        "y_duration": np.asarray(
            y_duration,
            dtype=np.int64,
        ),
        "y_step": np.asarray(
            y_step,
            dtype=np.int64,
        ),
        "piece_ids": np.asarray(
            source_piece_ids,
        ),
    }


def validate_sequences(sequences):
    sample_count = len(
        sequences["y_pitch"]
    )

    if sample_count == 0:
        raise ValueError(
            "No training sequences were created."
        )

    for feature_name in [
        "x_pitch",
        "x_duration",
        "x_step",
    ]:
        feature = sequences[feature_name]

        if feature.shape != (
            sample_count,
            SEQUENCE_LENGTH,
        ):
            raise ValueError(
                f"Unexpected shape for "
                f"{feature_name}: "
                f"{feature.shape}"
            )

    for target_name in [
        "y_pitch",
        "y_duration",
        "y_step",
        "piece_ids",
    ]:
        target = sequences[target_name]

        if len(target) != sample_count:
            raise ValueError(
                f"Unexpected length for "
                f"{target_name}."
            )


def save_sequences(name, sequences):
    validate_sequences(sequences)

    output_path = (
        SEQUENCES_DIR
        / f"{name}.npz"
    )

    np.savez_compressed(
        output_path,
        **sequences,
    )

    return output_path


def main():
    corpus = load_json(CORPUS_PATH)
    vocabulary = load_json(
        VOCABULARY_PATH
    )
    splits = load_json(SPLITS_PATH)

    pieces_by_id = {
        piece["id"]: piece
        for piece in corpus["pieces"]
    }

    pitch_to_id = create_value_to_id(
        vocabulary["pitch"]
    )

    duration_to_id = create_value_to_id(
        vocabulary["duration"]
    )

    step_to_id = create_value_to_id(
        vocabulary["step"]
    )

    split_piece_ids = {
        "pretrain_train": (
            splits["supporting"]["train"]
        ),
        "pretrain_validation": (
            splits["supporting"]["validation"]
        ),
        "pretrain_test": (
            splits["supporting"]["test"]
        ),
        "historical_finetune": (
            splits["historical_fine_tuning"]
        ),
    }

    SEQUENCES_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    sequence_information = {
        "sequence_length": SEQUENCE_LENGTH,
        "splits": {},
    }

    for split_name, piece_ids in (
        split_piece_ids.items()
    ):
        sequences = build_sequences(
            piece_ids,
            pieces_by_id,
            pitch_to_id,
            duration_to_id,
            step_to_id,
        )

        output_path = save_sequences(
            split_name,
            sequences,
        )

        sample_count = len(
            sequences["y_pitch"]
        )

        sequence_information[
            "splits"
        ][split_name] = {
            "piece_count": len(piece_ids),
            "sample_count": sample_count,
            "output_file": output_path.name,
        }

        print(
            f"{split_name}: "
            f"{len(piece_ids)} pieces, "
            f"{sample_count} sequences, "
            f"shape="
            f"{sequences['x_pitch'].shape}"
        )

    with INFO_PATH.open(
        "w",
        encoding="utf-8",
    ) as output_file:
        json.dump(
            sequence_information,
            output_file,
            indent=2,
            ensure_ascii=False,
        )

    print()
    print(f"Sequence length: {SEQUENCE_LENGTH}")
    print(f"Saved to: {SEQUENCES_DIR}")


if __name__ == "__main__":
    main()