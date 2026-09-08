from music21 import converter

from src.midi_writer import write_midi


def test_write_midi_preserves_note_count(
    tmp_path,
) -> None:
    events = [
        {
            "relative_pitch": 0,
            "absolute_midi": 64,
            "duration": 1.0,
            "step": 0.5,
        },
        {
            "relative_pitch": 0,
            "absolute_midi": 64,
            "duration": 1.0,
            "step": 0.5,
        },
        {
            "relative_pitch": 2,
            "absolute_midi": 66,
            "duration": 0.5,
            "step": 0.5,
        },
    ]

    output_path = tmp_path / "test_melody.mid"

    write_midi(
        events=events,
        output_path=output_path,
        tempo_bpm=84,
    )

    assert output_path.exists()
    assert output_path.stat().st_size > 0

    parsed_score = converter.parse(
        str(output_path)
    )

    parsed_notes = list(
        parsed_score.flatten().notes
    )

    assert len(parsed_notes) == len(events)


def test_write_midi_rejects_empty_events(
    tmp_path,
) -> None:
    output_path = tmp_path / "empty.mid"

    try:
        write_midi(
            events=[],
            output_path=output_path,
        )
    except ValueError as error:
        assert "At least one" in str(error)
    else:
        raise AssertionError(
            "Expected empty events to be rejected."
        )