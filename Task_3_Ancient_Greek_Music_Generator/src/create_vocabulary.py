import json
from collections import Counter
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "model_corpus.json"
)

OUTPUT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "vocabularies.json"
)


def load_model_corpus():
    if not INPUT_PATH.is_file():
        raise FileNotFoundError(
            f"Model corpus was not found: {INPUT_PATH}"
        )

    with INPUT_PATH.open(
        "r",
        encoding="utf-8",
    ) as input_file:
        return json.load(input_file)


def count_values(pieces, field):
    return Counter(
        event[field]
        for piece in pieces
        for event in piece["events"]
    )


def build_entries(counter):
    return [
        {
            "id": index,
            "value": value,
            "frequency": counter[value],
        }
        for index, value in enumerate(
            sorted(counter)
        )
    ]


def validate_events(pieces):
    for piece in pieces:
        for event_index, event in enumerate(
            piece["events"]
        ):
            if (
                event_index > 0
                and event["step_from_previous"] <= 0
            ):
                raise ValueError(
                    "Invalid non-positive step in "
                    f"{piece['id']} at event "
                    f"{event_index}."
                )


def create_vocabulary(corpus):
    pieces = corpus["pieces"]

    validate_events(pieces)

    pitch_counts = count_values(
        pieces,
        "relative_pitch",
    )

    duration_counts = count_values(
        pieces,
        "duration",
    )

    step_counts = count_values(
        pieces,
        "step_from_previous",
    )

    return {
        "representation": {
            "pitch": (
                "MIDI pitch relative to the "
                "first note of each piece"
            ),
            "duration": (
                "Length of the current note "
                "in quarterLength units"
            ),
            "step": (
                "Time from the previous note "
                "onset in quarterLength units"
            ),
        },
        "pitch": {
            "size": len(pitch_counts),
            "entries": build_entries(
                pitch_counts
            ),
        },
        "duration": {
            "size": len(duration_counts),
            "entries": build_entries(
                duration_counts
            ),
        },
        "step": {
            "size": len(step_counts),
            "entries": build_entries(
                step_counts
            ),
        },
    }


def save_vocabulary(vocabulary):
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as output_file:
        json.dump(
            vocabulary,
            output_file,
            indent=2,
            ensure_ascii=False,
        )


def print_vocabulary(name, section):
    print()
    print(
        f"{name} vocabulary size: "
        f"{section['size']}"
    )

    print("Most frequent values:")

    most_frequent = sorted(
        section["entries"],
        key=lambda entry: entry["frequency"],
        reverse=True,
    )[:10]

    for entry in most_frequent:
        print(
            f"  ID {entry['id']:>2} | "
            f"value={str(entry['value']):>7} | "
            f"frequency={entry['frequency']}"
        )


def main():
    corpus = load_model_corpus()

    vocabulary = create_vocabulary(corpus)

    save_vocabulary(vocabulary)

    print_vocabulary(
        "Pitch",
        vocabulary["pitch"],
    )

    print_vocabulary(
        "Duration",
        vocabulary["duration"],
    )

    print_vocabulary(
        "Step",
        vocabulary["step"],
    )

    print()
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()