import json
from copy import deepcopy
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "training_corpus.json"
)

OUTPUT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "model_corpus.json"
)

MAX_STEP = 4.0


def load_training_corpus():
    if not INPUT_PATH.is_file():
        raise FileNotFoundError(
            f"Training corpus was not found: {INPUT_PATH}"
        )

    with INPUT_PATH.open(
        "r",
        encoding="utf-8",
    ) as input_file:
        return json.load(input_file)


def find_invalid_steps(piece):
    invalid_events = []

    for event_index, event in enumerate(
        piece["events"]
    ):
        if event_index == 0:
            continue

        if event["step_from_previous"] <= 0:
            invalid_events.append(
                {
                    "event_index": event_index,
                    "step": event[
                        "step_from_previous"
                    ],
                }
            )

    return invalid_events


def clean_piece(piece):
    cleaned_piece = deepcopy(piece)
    clipped_steps = 0

    for event_index, event in enumerate(
        cleaned_piece["events"]
    ):
        if event_index == 0:
            event["step_from_previous"] = 0.0
            continue

        if event["step_from_previous"] > MAX_STEP:
            event["step_from_previous"] = MAX_STEP
            clipped_steps += 1

    cleaned_piece["model_preparation"] = {
        "clipped_long_steps": clipped_steps,
        "maximum_step": MAX_STEP,
    }

    return cleaned_piece, clipped_steps


def prepare_model_corpus(corpus):
    accepted_pieces = []
    rejected_pieces = []
    total_clipped_steps = 0

    for piece in corpus["pieces"]:
        invalid_steps = find_invalid_steps(piece)

        if invalid_steps:
            rejected_pieces.append(
                {
                    "id": piece["id"],
                    "title": piece["title"],
                    "reason": (
                        "simultaneous_or_"
                        "non_increasing_note_onsets"
                    ),
                    "invalid_events": invalid_steps,
                }
            )

            continue

        cleaned_piece, clipped_steps = (
            clean_piece(piece)
        )

        accepted_pieces.append(cleaned_piece)
        total_clipped_steps += clipped_steps

    supporting_pieces = [
        piece
        for piece in accepted_pieces
        if piece["corpus_type"] == "supporting"
    ]

    historical_pieces = [
        piece
        for piece in accepted_pieces
        if piece["corpus_type"] == "historical"
    ]

    supporting_notes = sum(
        piece["note_count"]
        for piece in supporting_pieces
    )

    historical_notes = sum(
        piece["note_count"]
        for piece in historical_pieces
    )

    return {
        "project": corpus["project"],
        "representation": corpus["representation"],
        "preparation": {
            "maximum_step": MAX_STEP,
            "rejection_policy": (
                "Reject pieces containing simultaneous "
                "or non-increasing note onsets."
            ),
            "long_step_policy": (
                "Clip onset gaps longer than four beats "
                "to four beats."
            ),
        },
        "statistics": {
            "input_pieces": len(corpus["pieces"]),
            "accepted_pieces": len(accepted_pieces),
            "rejected_pieces": len(rejected_pieces),
            "supporting_pieces": len(
                supporting_pieces
            ),
            "historical_pieces": len(
                historical_pieces
            ),
            "supporting_notes": supporting_notes,
            "historical_notes": historical_notes,
            "total_notes": (
                supporting_notes
                + historical_notes
            ),
            "clipped_long_steps": (
                total_clipped_steps
            ),
        },
        "rejected_pieces": rejected_pieces,
        "pieces": accepted_pieces,
    }


def save_model_corpus(corpus):
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as output_file:
        json.dump(
            corpus,
            output_file,
            indent=2,
            ensure_ascii=False,
        )


def main():
    training_corpus = load_training_corpus()

    model_corpus = prepare_model_corpus(
        training_corpus
    )

    save_model_corpus(model_corpus)

    statistics = model_corpus["statistics"]

    print(
        f"Input pieces: "
        f"{statistics['input_pieces']}"
    )

    print(
        f"Accepted pieces: "
        f"{statistics['accepted_pieces']}"
    )

    print(
        f"Rejected pieces: "
        f"{statistics['rejected_pieces']}"
    )

    print(
        f"Supporting pieces: "
        f"{statistics['supporting_pieces']}"
    )

    print(
        f"Historical pieces: "
        f"{statistics['historical_pieces']}"
    )

    print(
        f"Supporting notes: "
        f"{statistics['supporting_notes']}"
    )

    print(
        f"Historical notes: "
        f"{statistics['historical_notes']}"
    )

    print(
        f"Total notes: "
        f"{statistics['total_notes']}"
    )

    print(
        "Clipped long steps: "
        f"{statistics['clipped_long_steps']}"
    )

    print()
    print("Rejected pieces:")

    for piece in model_corpus["rejected_pieces"]:
        print(
            f"  {piece['title']}: "
            f"{piece['reason']}"
        )

    print()
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()