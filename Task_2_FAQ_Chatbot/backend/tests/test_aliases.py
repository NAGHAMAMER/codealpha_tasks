import json

import pytest

from services.faq_data import index_records, load_faqs
from services.match_policy import decide_match
from services.ranking import group_candidates
from settings import FAQ_PATH


def test_aliases_preserve_faq_identity():
    faqs = load_faqs(FAQ_PATH)
    records = index_records(faqs)
    assert len(records) > len(faqs) == 60
    assert len({record["id"] for record in records}) == len(records)
    assert {record["faq"]["id"] for record in records} == {faq["id"] for faq in faqs}


def test_aliases_do_not_create_false_ambiguity():
    candidates = [
        {"id": "a", "question": "A?", "answer": "A", "category": "test", "similarity": score}
        for score in (0.90, 0.89)
    ]
    candidates.append({"id": "b", "question": "B?", "answer": "B", "category": "test", "similarity": 0.65})
    result = decide_match(group_candidates(candidates), 0.60, 0.04)
    assert result["matched"] is True
    assert result["faq_id"] == "a"


def test_conflicting_alias_rejected():
    with pytest.raises(ValueError):
        index_records([
            {"id": "a", "question": "First?", "aliases": ["Same?"]},
            {"id": "b", "question": "Second?", "aliases": ["Same?"]},
        ])


def test_duplicate_phrasing_within_faq_is_deduplicated():
    assert len(index_records([{"id": "a", "question": "Hi?", "aliases": [" hi? "]}])) == 1


@pytest.mark.parametrize("aliases", [None, "text", [123], [" "]])
def test_invalid_aliases(tmp_path, aliases):
    path = tmp_path / "faqs.json"
    path.write_text(json.dumps([{
        "id": "a", "question": "A?", "answer": "A", "category": "test", "aliases": aliases,
    }]), encoding="utf-8")
    with pytest.raises(ValueError):
        load_faqs(path)
