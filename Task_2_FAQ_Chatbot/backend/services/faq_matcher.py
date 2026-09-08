from pathlib import Path

from settings import FAQ_PATH, MAX_QUERY_CHARACTERS, MIN_SCORE_MARGIN, SIMILARITY_THRESHOLD
from services.embeddings import encode_texts
from services.faq_data import load_faqs
from services.match_policy import decide_match
from services.ranking import group_candidates
from services.preprocessing import preprocess_text
from services.vector_store import open_index


class FAQMatcher:
    def __init__(
        self, data_path: Path = FAQ_PATH,
        threshold: float = SIMILARITY_THRESHOLD,
        min_margin: float = MIN_SCORE_MARGIN,
    ):
        if not 0 <= threshold <= 1 or not 0 <= min_margin <= 2:
            raise ValueError("Invalid matching thresholds.")
        self.threshold = threshold
        self.min_margin = min_margin
        self.faqs = load_faqs(data_path)
        self.collection = open_index(self.faqs)

    def match(self, question: str) -> dict:
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Please enter a question.")
        if len(question) > MAX_QUERY_CHARACTERS:
            raise ValueError(f"Questions must not exceed {MAX_QUERY_CHARACTERS} characters.")
        cleaned = preprocess_text(question)
        if not cleaned:
            return decide_match([], self.threshold, self.min_margin)
        result = self.collection.query(
            query_embeddings=encode_texts([cleaned]),
            # Small FAQ corpus: retrieve all variants, then compare distinct FAQs.
            n_results=self.collection.count(),
            include=["documents", "metadatas", "distances"],
        )
        candidates = []
        for index, faq_id in enumerate(result["ids"][0]):
            metadata = result["metadatas"][0][index]
            candidates.append({
                "id": metadata["faq_id"], "question": metadata["question"],
                "answer": metadata["answer"], "category": metadata["category"],
                # Chroma returns cosine DISTANCE; similarity = 1 - distance.
                "similarity": 1.0 - float(result["distances"][0][index]),
            })
        return decide_match(group_candidates(candidates), self.threshold, self.min_margin)
