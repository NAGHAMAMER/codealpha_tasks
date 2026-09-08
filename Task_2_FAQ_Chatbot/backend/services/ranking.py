def group_candidates(candidates: list[dict]) -> list[dict]:
    """Keep the strongest phrasing for each FAQ before ambiguity checks."""
    best = {}
    for candidate in candidates:
        faq_id = candidate["id"]
        if faq_id not in best or candidate["similarity"] > best[faq_id]["similarity"]:
            best[faq_id] = candidate
    return sorted(best.values(), key=lambda item: item["similarity"], reverse=True)
