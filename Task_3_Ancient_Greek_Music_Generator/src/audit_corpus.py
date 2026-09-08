import csv
from pathlib import Path

from music21 import chord, converter, note


PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "greek_folk"
)

OUTPUT_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "greek_folk_audit.csv"
)

MIN_EVENTS = 24
MIN_MIDI = 21
MAX_MIDI = 108


def analyze_part(part):
    elements = list(
        part.flatten().notesAndRests
    )

    regular_notes = [
        element
        for element in elements
        if isinstance(element, note.Note)
    ]

    chords = [
        element
        for element in elements
        if isinstance(element, chord.Chord)
    ]

    unison_chords = []
    real_chords = []

    for musical_chord in chords:
        unique_midi = {
            pitch.midi
            for pitch in musical_chord.pitches
        }

        if len(unique_midi) == 1:
            unison_chords.append(musical_chord)
        else:
            real_chords.append(musical_chord)

    pitches = [
        musical_note.pitch.midi
        for musical_note in regular_notes
    ]

    for musical_chord in unison_chords:
        pitches.append(
            musical_chord.pitches[0].midi
        )

    return {
        "regular_notes": len(regular_notes),
        "unison_chords": len(unison_chords),
        "real_chords": len(real_chords),
        "rests": sum(
            isinstance(element, note.Rest)
            for element in elements
        ),
        "usable_events": (
            len(regular_notes)
            + len(unison_chords)
        ),
        "lowest_midi": min(pitches) if pitches else None,
        "highest_midi": max(pitches) if pitches else None,
        "musical_length": round(
            float(part.highestTime),
            4,
        ),
    }


def choose_melody_part(parts):
    analyses = [
        analyze_part(part)
        for part in parts
    ]

    monophonic_candidates = [
        (index, analysis)
        for index, analysis in enumerate(analyses)
        if analysis["real_chords"] == 0
    ]

    if monophonic_candidates:
        return max(
            monophonic_candidates,
            key=lambda item: item[1]["usable_events"],
        )

    return max(
        enumerate(analyses),
        key=lambda item: item[1]["usable_events"],
    )


def validate_analysis(analysis):
    reasons = []

    if analysis["usable_events"] < MIN_EVENTS:
        reasons.append(
            f"fewer_than_{MIN_EVENTS}_events"
        )

    if analysis["real_chords"] > 0:
        reasons.append("contains_real_chords")

    lowest = analysis["lowest_midi"]
    highest = analysis["highest_midi"]

    if lowest is None or highest is None:
        reasons.append("no_usable_pitches")
    elif lowest < MIN_MIDI or highest > MAX_MIDI:
        reasons.append("pitch_out_of_range")

    if reasons:
        return "rejected", ";".join(reasons)

    return "accepted", ""


def audit_file(midi_path):
    try:
        score = converter.parse(midi_path)
        parts = list(score.parts)

        if not parts:
            return {
                "filename": midi_path.name,
                "status": "rejected",
                "reason": "no_parts",
            }

        part_index, analysis = choose_melody_part(parts)
        status, reason = validate_analysis(analysis)

        return {
            "filename": midi_path.name,
            "status": status,
            "reason": reason,
            "part_count": len(parts),
            "selected_part": part_index,
            **analysis,
        }

    except Exception as error:
        return {
            "filename": midi_path.name,
            "status": "error",
            "reason": (
                f"{type(error).__name__}: {error}"
            ),
        }


def find_midi_files(input_dir):
    return sorted(
        [
            path
            for path in input_dir.rglob("*")
            if (
                path.is_file()
                and path.suffix.lower()
                in {".mid", ".midi"}
            )
        ],
        key=lambda path: path.name.lower(),
    )


def save_report(records):
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fieldnames = [
        "filename",
        "status",
        "reason",
        "part_count",
        "selected_part",
        "regular_notes",
        "unison_chords",
        "real_chords",
        "rests",
        "usable_events",
        "lowest_midi",
        "highest_midi",
        "musical_length",
    ]

    with OUTPUT_PATH.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as output_file:
        writer = csv.DictWriter(
            output_file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        for record in records:
            writer.writerow(record)


def main():
    midi_files = find_midi_files(INPUT_DIR)

    if not midi_files:
        raise FileNotFoundError(
            f"No MIDI files found in {INPUT_DIR}"
        )

    records = [
        audit_file(midi_path)
        for midi_path in midi_files
    ]

    save_report(records)

    accepted = [
        record
        for record in records
        if record["status"] == "accepted"
    ]

    rejected = [
        record
        for record in records
        if record["status"] == "rejected"
    ]

    errors = [
        record
        for record in records
        if record["status"] == "error"
    ]

    total_usable_events = sum(
        record.get("usable_events", 0)
        for record in accepted
    )

    print(f"Discovered MIDI files: {len(records)}")
    print(f"Accepted: {len(accepted)}")
    print(f"Rejected: {len(rejected)}")
    print(f"Errors: {len(errors)}")
    print(
        "Usable events in accepted files: "
        f"{total_usable_events}"
    )

    if rejected or errors:
        print()
        print("Files requiring review:")

        for record in rejected + errors:
            print(
                f"  {record['filename']}: "
                f"{record['status']} - "
                f"{record['reason']}"
            )

    print()
    print(f"Audit report: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()