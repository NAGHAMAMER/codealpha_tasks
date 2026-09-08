import json
import random
from collections import Counter, defaultdict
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
    / "splits.json"
)

RANDOM_SEED = 42
TRAIN_RATIO = 0.80
VALIDATION_RATIO = 0.10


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


def split_group(piece_ids, random_generator):
    shuffled_ids = list(piece_ids)
    random_generator.shuffle(shuffled_ids)

    total = len(shuffled_ids)

    train_count = round(
        total * TRAIN_RATIO
    )

    validation_count = max(
        1,
        round(total * VALIDATION_RATIO),
    )

    if train_count + validation_count >= total:
        raise ValueError(
            "Not enough pieces to create all splits."
        )

    train_end = train_count

    validation_end = (
        train_count
        + validation_count
    )

    return {
        "train": shuffled_ids[:train_end],
        "validation": shuffled_ids[
            train_end:validation_end
        ],
        "test": shuffled_ids[validation_end:],
    }


def create_supporting_splits(pieces):
    grouped_ids = defaultdict(list)

    for piece in pieces:
        grouped_ids[
            piece["dance_type"]
        ].append(piece["id"])

    random_generator = random.Random(
        RANDOM_SEED
    )

    combined = {
        "train": [],
        "validation": [],
        "test": [],
    }

    by_dance = {}

    for dance_type in sorted(grouped_ids):
        group_split = split_group(
            grouped_ids[dance_type],
            random_generator,
        )

        by_dance[dance_type] = group_split

        for split_name in combined:
            combined[split_name].extend(
                group_split[split_name]
            )

    for split_name in combined:
        combined[split_name].sort()

    return combined, by_dance


def validate_splits(
    supporting_ids,
    combined_splits,
):
    train = set(combined_splits["train"])
    validation = set(
        combined_splits["validation"]
    )
    test = set(combined_splits["test"])

    if train & validation:
        raise ValueError(
            "Train and validation overlap."
        )

    if train & test:
        raise ValueError(
            "Train and test overlap."
        )

    if validation & test:
        raise ValueError(
            "Validation and test overlap."
        )

    combined_ids = (
        train
        | validation
        | test
    )

    if combined_ids != set(supporting_ids):
        raise ValueError(
            "The splits do not cover every "
            "supporting piece exactly once."
        )


def count_dances(piece_ids, pieces_by_id):
    return dict(
        Counter(
            pieces_by_id[piece_id][
                "dance_type"
            ]
            for piece_id in piece_ids
        )
    )


def main():
    corpus = load_model_corpus()
    pieces = corpus["pieces"]

    pieces_by_id = {
        piece["id"]: piece
        for piece in pieces
    }

    supporting_pieces = [
        piece
        for piece in pieces
        if piece["corpus_type"] == "supporting"
    ]

    historical_pieces = [
        piece
        for piece in pieces
        if piece["corpus_type"] == "historical"
    ]

    combined_splits, by_dance = (
        create_supporting_splits(
            supporting_pieces
        )
    )

    supporting_ids = [
        piece["id"]
        for piece in supporting_pieces
    ]

    validate_splits(
        supporting_ids,
        combined_splits,
    )

    output = {
        "random_seed": RANDOM_SEED,
        "split_unit": "complete_piece",
        "supporting": {
            "train": combined_splits["train"],
            "validation": (
                combined_splits["validation"]
            ),
            "test": combined_splits["test"],
            "by_dance": by_dance,
        },
        "historical_fine_tuning": [
            piece["id"]
            for piece in historical_pieces
        ],
    }

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as output_file:
        json.dump(
            output,
            output_file,
            indent=2,
            ensure_ascii=False,
        )

    print(
        f"Supporting pieces: "
        f"{len(supporting_pieces)}"
    )

    for split_name in [
        "train",
        "validation",
        "test",
    ]:
        piece_ids = combined_splits[
            split_name
        ]

        dance_counts = count_dances(
            piece_ids,
            pieces_by_id,
        )

        print(
            f"{split_name.title()}: "
            f"{len(piece_ids)} pieces | "
            f"{dance_counts}"
        )

    print(
        "Historical fine-tuning: "
        f"{len(historical_pieces)} pieces"
    )

    print(
        "Historical IDs: "
        f"{output['historical_fine_tuning']}"
    )

    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()