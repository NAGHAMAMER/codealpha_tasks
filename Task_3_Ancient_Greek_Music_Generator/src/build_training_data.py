import csv
import json
import re
from pathlib import Path

from music21 import converter

from preprocess_corpus import extract_part_events


PROJECT_DIR = Path(__file__).resolve().parent.parent

GREEK_FOLK_DIR = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "greek_folk"
)

AUDIT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "greek_folk_audit.csv"
)

HISTORICAL_CORPUS_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "corpus.json"
)

OUTPUT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "training_corpus.json"
)


def create_piece_id(filename):
    stem = Path(filename).stem.lower()

    normalized = re.sub(
        r"[^a-z0-9]+",
        "_",
        stem,
    )

    return normalized.strip("_")


def add_relative_pitches(events):
    """
    Represent every pitch relative to the first note.

    Example:
    first note MIDI 67 -> relative pitch 0
    next note MIDI 69  -> relative pitch 2
    """

    if not events:
        raise ValueError(
            "Cannot normalize an empty melody."
        )

    root_midi = events[0]["midi"]
    normalized_events = []

    for event in events:
        normalized_event = dict(event)

        normalized_event["relative_pitch"] = (
            event["midi"] - root_midi
        )

        normalized_events.append(
            normalized_event
        )

    return normalized_events, root_midi


def load_audit_records():
    if not AUDIT_PATH.is_file():
        raise FileNotFoundError(
            f"Audit file was not found: {AUDIT_PATH}"
        )

    with AUDIT_PATH.open(
        "r",
        encoding="utf-8",
        newline="",
    ) as audit_file:
        return list(
            csv.DictReader(audit_file)
        )


def find_midi_file(filename):
    matches = list(
        GREEK_FOLK_DIR.rglob(filename)
    )

    if len(matches) != 1:
        raise ValueError(
            f"Expected one file named {filename}, "
            f"but found {len(matches)}."
        )

    return matches[0]


def detect_dance_type(filename):
    lowercase_name = filename.lower()

    if lowercase_name.startswith("mpalos"):
        return "balos"

    if lowercase_name.startswith("syrtos"):
        return "syrtos"

    return "unknown"


def process_supporting_piece(record):
    filename = record["filename"]
    midi_path = find_midi_file(filename)

    score = converter.parse(midi_path)
    parts = list(score.parts)

    part_index = int(record["selected_part"])

    if part_index >= len(parts):
        raise ValueError(
            f"Part {part_index} does not exist "
            f"in {filename}."
        )

    events, statistics = extract_part_events(
        parts[part_index]
    )

    expected_events = int(
        record["usable_events"]
    )

    if len(events) != expected_events:
        raise ValueError(
            f"Audit mismatch for {filename}: "
            f"expected {expected_events}, "
            f"extracted {len(events)}."
        )

    normalized_events, root_midi = (
        add_relative_pitches(events)
    )

    return {
        "id": create_piece_id(filename),
        "title": Path(filename).stem,
        "source_file": filename,
        "corpus_type": "supporting",
        "tradition": "greek_aegean_folk",
        "dance_type": detect_dance_type(
            filename
        ),
        "selected_part_index": part_index,
        "root_midi": root_midi,
        "note_count": len(normalized_events),
        "events": normalized_events,
        "statistics": statistics,
    }


def load_supporting_pieces():
    records = load_audit_records()

    accepted_records = [
        record
        for record in records
        if record["status"] == "accepted"
    ]

    return [
        process_supporting_piece(record)
        for record in accepted_records
    ]


def load_historical_pieces():
    if not HISTORICAL_CORPUS_PATH.is_file():
        raise FileNotFoundError(
            "Historical corpus was not found: "
            f"{HISTORICAL_CORPUS_PATH}"
        )

    with HISTORICAL_CORPUS_PATH.open(
        "r",
        encoding="utf-8",
    ) as corpus_file:
        historical_corpus = json.load(
            corpus_file
        )

    pieces = []

    for source_piece in historical_corpus["pieces"]:
        events, root_midi = add_relative_pitches(
            source_piece["events"]
        )

        pieces.append(
            {
                "id": source_piece["id"],
                "title": source_piece["title"],
                "source_file": (
                    source_piece["source_file"]
                ),
                "source_url": (
                    source_piece["source_url"]
                ),
                "corpus_type": "historical",
                "tradition": "ancient_greek",
                "dance_type": None,
                "selected_part_index": (
                    source_piece[
                        "selected_part_index"
                    ]
                ),
                "root_midi": root_midi,
                "note_count": len(events),
                "events": events,
                "statistics": (
                    source_piece["statistics"]
                ),
            }
        )

    return pieces


def build_training_corpus():
    supporting_pieces = (
        load_supporting_pieces()
    )

    historical_pieces = (
        load_historical_pieces()
    )

    all_pieces = (
        supporting_pieces
        + historical_pieces
    )

    supporting_notes = sum(
        piece["note_count"]
        for piece in supporting_pieces
    )

    historical_notes = sum(
        piece["note_count"]
        for piece in historical_pieces
    )

    all_relative_pitches = [
        event["relative_pitch"]
        for piece in all_pieces
        for event in piece["events"]
    ]

    return {
        "project": (
            "Ancient Greek-Inspired "
            "AI Music Generator"
        ),
        "representation": {
            "pitch": (
                "MIDI pitch relative to each "
                "piece's first note"
            ),
            "duration": (
                "quarterLength normalized to "
                "a denominator of at most 12"
            ),
            "step": (
                "time from the previous note onset"
            ),
        },
        "statistics": {
            "total_pieces": len(all_pieces),
            "supporting_pieces": len(
                supporting_pieces
            ),
            "historical_pieces": len(
                historical_pieces
            ),
            "total_notes": (
                supporting_notes
                + historical_notes
            ),
            "supporting_notes": supporting_notes,
            "historical_notes": historical_notes,
            "lowest_relative_pitch": min(
                all_relative_pitches
            ),
            "highest_relative_pitch": max(
                all_relative_pitches
            ),
        },
        "pieces": all_pieces,
    }


def save_training_corpus(corpus):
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
    corpus = build_training_corpus()
    save_training_corpus(corpus)

    statistics = corpus["statistics"]

    print(
        f"Total pieces: "
        f"{statistics['total_pieces']}"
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
        "Relative pitch range: "
        f"{statistics['lowest_relative_pitch']} "
        f"to "
        f"{statistics['highest_relative_pitch']}"
    )

    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()