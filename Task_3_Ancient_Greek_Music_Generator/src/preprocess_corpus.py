import json
from fractions import Fraction
from pathlib import Path

from music21 import chord, converter, note


PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw" / "historical"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
OUTPUT_PATH = PROCESSED_DIR / "corpus.json"


SOURCES = [
    {
        "id": "seikilos_epitaph",
        "title": "Seikilos Epitaph",
        "filename": "seikilos_epitaph.mid",
        "part_index": 1,
        "source_url": (
            "https://www.mfiles.co.uk/"
            "scores/seikilos-epitaph.htm"
        ),
    },
    {
        "id": "first_delphic_hymn",
        "title": "First Delphic Hymn to Apollo",
        "filename": "first_delphic_hymn.mid",
        "part_index": 0,
        "source_url": (
            "https://en.wikipedia.org/wiki/"
            "File:1st_delphic_hymn.mid"
        ),
    },
]


def normalize_time(value):
    """
    Convert MIDI timing values into stable fractions.

    Examples:
    0.666666 becomes 0.6667
    1.666666 becomes 1.6667
    """

    fraction = Fraction(float(value)).limit_denominator(12)

    return round(float(fraction), 4)


def chord_to_single_pitch(musical_chord):
    """
    Return one pitch when a chord only repeats the same note.

    B4.B4 becomes B4.
    A real chord such as C4.E4.G4 returns None.
    """

    unique_pitches = {
        pitch.midi: pitch
        for pitch in musical_chord.pitches
    }

    if len(unique_pitches) != 1:
        return None

    return next(iter(unique_pitches.values()))


def extract_pitch_event(element):
    if isinstance(element, note.Note):
        return {
            "pitch": element.pitch,
            "converted_from_unison": False,
        }

    if isinstance(element, chord.Chord):
        single_pitch = chord_to_single_pitch(element)

        if single_pitch is None:
            return None

        return {
            "pitch": single_pitch,
            "converted_from_unison": True,
        }

    return None


def extract_part_events(part):
    musical_elements = list(
        part.flatten().notesAndRests
    )

    raw_events = []
    converted_unisons = 0
    skipped_real_chords = 0

    for element in musical_elements:
        pitch_event = extract_pitch_event(element)

        if (
            isinstance(element, chord.Chord)
            and pitch_event is None
        ):
            skipped_real_chords += 1
            continue

        if pitch_event is None:
            continue

        if pitch_event["converted_from_unison"]:
            converted_unisons += 1

        raw_events.append(
            {
                "pitch": pitch_event["pitch"],
                "offset": float(element.offset),
                "duration": float(
                    element.quarterLength
                ),
            }
        )

    raw_events.sort(
        key=lambda event: event["offset"]
    )

    if not raw_events:
        raise ValueError(
            "The selected part contains no usable melody notes."
        )

    first_offset = raw_events[0]["offset"]
    previous_offset = None
    previous_midi = None
    processed_events = []

    for index, event in enumerate(raw_events):
        midi_number = int(event["pitch"].midi)

        offset = (
            event["offset"]
            - first_offset
        )

        if previous_offset is None:
            step_from_previous = 0.0
            interval_from_previous = None
        else:
            step_from_previous = (
                offset
                - previous_offset
            )

            interval_from_previous = (
                midi_number
                - previous_midi
            )

        processed_events.append(
            {
                "index": index,
                "pitch": event[
                    "pitch"
                ].nameWithOctave,
                "midi": midi_number,
                "offset": normalize_time(offset),
                "duration": normalize_time(
                    event["duration"]
                ),
                "step_from_previous": normalize_time(
                    step_from_previous
                ),
                "interval_from_previous": (
                    interval_from_previous
                ),
            }
        )

        previous_offset = offset
        previous_midi = midi_number

    statistics = {
        "note_count": len(processed_events),
        "converted_unison_chords": converted_unisons,
        "skipped_real_chords": skipped_real_chords,
        "lowest_midi": min(
            event["midi"]
            for event in processed_events
        ),
        "highest_midi": max(
            event["midi"]
            for event in processed_events
        ),
    }

    return processed_events, statistics


def process_source(source):
    midi_path = RAW_DIR / source["filename"]

    if not midi_path.is_file():
        raise FileNotFoundError(
            f"Missing MIDI file: {midi_path}"
        )

    score = converter.parse(midi_path)
    parts = list(score.parts)
    part_index = source["part_index"]

    if part_index >= len(parts):
        raise ValueError(
            f"{source['filename']} contains "
            f"{len(parts)} parts, but part "
            f"{part_index} was requested."
        )

    events, statistics = extract_part_events(
        parts[part_index]
    )

    return {
        "id": source["id"],
        "title": source["title"],
        "source_file": source["filename"],
        "source_url": source["source_url"],
        "selected_part_index": part_index,
        "representation": (
            "monophonic pitch, duration, timing, "
            "and melodic interval sequence"
        ),
        "statistics": statistics,
        "events": events,
    }


def build_corpus():
    pieces = [
        process_source(source)
        for source in SOURCES
    ]

    total_notes = sum(
        piece["statistics"]["note_count"]
        for piece in pieces
    )

    return {
        "project": (
            "Ancient Greek-Inspired "
            "AI Music Generator"
        ),
        "piece_count": len(pieces),
        "total_notes": total_notes,
        "pieces": pieces,
    }


def save_corpus(corpus):
    PROCESSED_DIR.mkdir(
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
    corpus = build_corpus()
    save_corpus(corpus)

    print(
        f"Processed pieces: "
        f"{corpus['piece_count']}"
    )

    print(
        f"Total clean notes: "
        f"{corpus['total_notes']}"
    )

    for piece in corpus["pieces"]:
        statistics = piece["statistics"]

        print()
        print(piece["title"])
        print(
            f"  Notes: "
            f"{statistics['note_count']}"
        )
        print(
            "  Converted unison chords: "
            f"{statistics['converted_unison_chords']}"
        )
        print(
            "  Skipped real chords: "
            f"{statistics['skipped_real_chords']}"
        )
        print(
            "  MIDI range: "
            f"{statistics['lowest_midi']} "
            f"to {statistics['highest_midi']}"
        )

    print()
    print(f"Saved corpus to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()