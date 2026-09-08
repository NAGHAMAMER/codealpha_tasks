from src.generation import (
    GenerationSettings,
    MusicGenerator,
)


def test_final_model_generates_valid_events() -> None:
    generator = MusicGenerator()

    events = generator.generate(
        GenerationSettings(
            event_count=16,
            random_seed=2026,
            seed_index=0,
        )
    )

    assert len(events) == 16

    for event in events:
        assert 21 <= event["absolute_midi"] <= 108
        assert event["duration"] > 0
        assert event["step"] > 0