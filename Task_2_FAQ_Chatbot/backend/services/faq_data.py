import hashlib
import json
from pathlib import Path

from settings import MODEL_NAME, PIPELINE_VERSION


def load_faqs(path: Path) -> list[dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, list) or not data:
        raise ValueError("FAQ data must be a non-empty list.")
    ids, questions = set(), set()
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Each FAQ must be an object.")
        for key in ("id", "category", "question", "answer"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"Every FAQ needs a non-empty {key}.")
            item[key] = item[key].strip()
        normalized = " ".join(item["question"].casefold().split())
        if item["id"] in ids or normalized in questions:
            raise ValueError("FAQ IDs and questions must be unique.")
        ids.add(item["id"])
        questions.add(normalized)
        aliases = item.get("aliases", [])
        if not isinstance(aliases, list) or any(
            not isinstance(value, str) or not value.strip() for value in aliases
        ):
            raise ValueError("FAQ aliases must be a list of non-empty strings.")
        item["aliases"] = [value.strip() for value in aliases]
    return data


def index_records(faqs: list[dict]) -> list[dict]:
    """Each phrasing has a vector but retains its parent FAQ identity."""
    records = []
    owners = {}
    for faq in faqs:
        for text in [faq["question"], *faq.get("aliases", [])]:
            normalized = " ".join(text.casefold().split())
            owner = owners.get(normalized)
            if owner is not None:
                if owner != faq["id"]:
                    raise ValueError("A question phrasing belongs to multiple FAQs.")
                continue
            owners[normalized] = faq["id"]
            records.append({"id": f"record-{len(records)}", "text": text, "faq": faq})
    return records


def collection_name(faqs: list[dict]) -> str:
    """Changing data/model/pipeline selects a new collection, not stale records."""
    payload = json.dumps(
        {"faqs": faqs, "model": MODEL_NAME, "pipeline": PIPELINE_VERSION},
        sort_keys=True, ensure_ascii=False,
    ).encode("utf-8")
    return "faqs_" + hashlib.sha256(payload).hexdigest()[:20]
