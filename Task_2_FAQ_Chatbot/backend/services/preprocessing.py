import re
import unicodedata

from nltk.tokenize import wordpunct_tokenize

ABBREVIATIONS = {
    "AI": "artificial intelligence",
    "ML": "machine learning",
    "DL": "deep learning",
    "NLP": "natural language processing",
}


def preprocess_text(text: str) -> str:
    """Light English cleanup; preserve sentence order, punctuation and negation."""
    if not isinstance(text, str):
        raise ValueError("Text must be a string.")
    cleaned = " ".join(unicodedata.normalize("NFKC", text).split())
    tokens = wordpunct_tokenize(cleaned)
    if not any(token.isalpha() for token in tokens):
        return ""
    for short, expanded in ABBREVIATIONS.items():
        cleaned = re.sub(rf"\b{short}\b", expanded, cleaned, flags=re.IGNORECASE)
    return cleaned
