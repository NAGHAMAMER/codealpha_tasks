import json
from collections import Counter
from pathlib import Path
from statistics import median


PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "training_corpus.json"
)


def print_counter(title, counter, limit=15):
    print()
    print(title)
    print(f"Unique values: {len(counter)}")

    for value, count in counter.most_common(limit):
        print(f"  {str(value):>8}: {count}")


def load_corpus():
    if not INPUT_PATH.is_file():
        raise FileNotFoundError(
            f"Training corpus was not found: {INPUT_PATH}"
        )

    with INPUT_PATH.open(
        "r",
        encoding="utf-8",
    ) as input_file:
        return json.load(input_file)


def main():
    corpus = load_corpus()
    pieces = corpus["pieces"]

    relative_pitches = Counter()
    durations = Counter()
    steps = Counter()
    intervals = Counter()
    piece_lengths = []

    non_positive_steps = []
    long_durations = []
    long_steps = []

    for piece in pieces:
        events = piece["events"]
        piece_lengths.append(len(events))

        for event_index, event in enumerate(events):
            relative_pitches[
                event["relative_pitch"]
            ] += 1

            durations[
                event["duration"]
            ] += 1

            steps[
                event["step_from_previous"]
            ] += 1

            interval = event[
                "interval_from_previous"
            ]

            if interval is not None:
                intervals[interval] += 1

            step = event["step_from_previous"]
            duration = event["duration"]

            if (
                event_index > 0
                and step <= 0
            ):
                non_positive_steps.append(
                    {
                        "piece": piece["id"],
                        "index": event_index,
                        "step": step,
                    }
                )

            if duration > 4:
                long_durations.append(
                    {
                        "piece": piece["id"],
                        "index": event_index,
                        "duration": duration,
                    }
                )

            if step > 4:
                long_steps.append(
                    {
                        "piece": piece["id"],
                        "index": event_index,
                        "step": step,
                    }
                )

    print(f"Pieces: {len(pieces)}")
    print(
        "Events: "
        f"{sum(piece_lengths)}"
    )
    print(
        "Piece length: "
        f"min={min(piece_lengths)}, "
        f"median={median(piece_lengths)}, "
        f"max={max(piece_lengths)}"
    )

    print_counter(
        "Relative pitch frequencies",
        relative_pitches,
    )

    print_counter(
        "Duration frequencies",
        durations,
    )

    print_counter(
        "Step frequencies",
        steps,
    )

    print_counter(
        "Melodic interval frequencies",
        intervals,
    )

    print()
    print(
        "Non-positive steps after first event: "
        f"{len(non_positive_steps)}"
    )

    print(
        "Durations greater than 4 beats: "
        f"{len(long_durations)}"
    )

    print(
        "Steps greater than 4 beats: "
        f"{len(long_steps)}"
    )

    if non_positive_steps:
        print()
        print("First non-positive step examples:")

        for example in non_positive_steps[:10]:
            print(f"  {example}")

    if long_durations:
        print()
        print("First long-duration examples:")

        for example in long_durations[:10]:
            print(f"  {example}")

    if long_steps:
        print()
        print("First long-step examples:")

        for example in long_steps[:10]:
            print(f"  {example}")


if __name__ == "__main__":
    main()