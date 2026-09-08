from functools import lru_cache

from settings import MODEL_CACHE, MODEL_NAME


@lru_cache(maxsize=1)
def get_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        MODEL_NAME,
        cache_folder=str(MODEL_CACHE),
        device="cpu",
        trust_remote_code=False,
    )


def encode_texts(texts: list[str]) -> list[list[float]]:
    model = get_model()
    # Do not silently truncate a question that exceeds the model token limit.
    lengths = model.tokenizer(texts, truncation=False, padding=False)["input_ids"]
    if any(len(ids) > model.max_seq_length for ids in lengths):
        raise ValueError("A question is too long for the embedding model. Please shorten it.")
    return model.encode(
        texts, normalize_embeddings=True, show_progress_bar=False,
        batch_size=16, convert_to_numpy=True,
    ).tolist()
