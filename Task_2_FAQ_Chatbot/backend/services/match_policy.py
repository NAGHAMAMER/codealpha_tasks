import math


def decide_match(candidates: list[dict], threshold: float, min_margin: float) -> dict:
    fallback = {
        "matched": False,
        "answer": "I could not find a clear answer in the FAQ collection. Please rephrase your question or ask about AI and programming.",
        "matched_question": None, "faq_id": None, "category": None,
        "similarity": 0.0,
    }
    if not candidates:
        return fallback
    if any(not math.isfinite(item["similarity"]) for item in candidates):
        return fallback
    candidates = sorted(candidates, key=lambda item: item["similarity"], reverse=True)
    best = candidates[0]
    score = max(-1.0, min(1.0, best["similarity"]))
    second = candidates[1]["similarity"] if len(candidates) > 1 else -1.0
    if score < threshold or score - second < min_margin:
        return {**fallback, "similarity": round(score, 4)}
    return {
        "matched": True, "answer": best["answer"],
        "matched_question": best["question"], "faq_id": best["id"],
        "category": best["category"], "similarity": round(score, 4),
    }
