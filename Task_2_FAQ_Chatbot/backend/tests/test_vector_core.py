import copy
import json
import tempfile
import unittest
from pathlib import Path

from settings import FAQ_PATH
from services.faq_data import collection_name, load_faqs
from services.match_policy import decide_match


def candidate(score, identifier="test"):
    return {"similarity": score, "id": identifier, "question": "Question?", "answer": "Answer.", "category": "AI"}


class CoreTests(unittest.TestCase):
    def test_sixty_faqs(self):
        self.assertEqual(len(load_faqs(FAQ_PATH)), 60)

    def test_six_balanced_categories(self):
        faqs = load_faqs(FAQ_PATH)
        categories = {item["category"] for item in faqs}
        self.assertEqual(len(categories), 6)
        for category in categories:
            self.assertEqual(sum(item["category"] == category for item in faqs), 10)

    def test_answer_change_changes_index_name(self):
        faqs = load_faqs(FAQ_PATH)
        changed = copy.deepcopy(faqs)
        changed[0]["answer"] += " Updated."
        self.assertNotEqual(collection_name(faqs), collection_name(changed))

    def test_duplicate_ids_rejected(self):
        data = load_faqs(FAQ_PATH)
        data[1]["id"] = data[0]["id"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "faqs.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_faqs(path)

    def test_strong_match(self):
        self.assertTrue(decide_match([candidate(.9), candidate(.5)], .55, .04)["matched"])

    def test_weak_match(self):
        self.assertFalse(decide_match([candidate(.3)], .55, .04)["matched"])

    def test_ambiguous_match(self):
        self.assertFalse(decide_match([candidate(.8), candidate(.79)], .55, .04)["matched"])

    def test_empty_results(self):
        self.assertFalse(decide_match([], .55, .04)["matched"])

    def test_nan_rejected(self):
        self.assertFalse(decide_match([candidate(float("nan"))], .55, .04)["matched"])

    def test_best_result_sorted(self):
        result = decide_match([candidate(.5, "low"), candidate(.9, "high")], .55, .04)
        self.assertEqual(result["faq_id"], "high")


if __name__ == "__main__":
    unittest.main()
