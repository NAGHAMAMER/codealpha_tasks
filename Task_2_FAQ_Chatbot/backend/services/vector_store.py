from settings import DB_PATH, MODEL_NAME
from services.embeddings import encode_texts
from services.faq_data import collection_name, index_records
from services.preprocessing import preprocess_text


def get_client():
    import chromadb

    return chromadb.PersistentClient(path=str(DB_PATH))


def build_index(faqs: list[dict]) -> tuple[str, int]:
    name = collection_name(faqs)
    records = index_records(faqs)
    client = get_client()
    collection = client.get_or_create_collection(
        name=name, embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}},
        metadata={"model": MODEL_NAME, "ready": False},
    )
    if collection.count() == len(records) and (collection.metadata or {}).get("ready"):
        return name, collection.count()

    collection.modify(metadata={"model": MODEL_NAME, "ready": False})
    texts = [preprocess_text(item["text"]) for item in records]
    if not all(texts):
        raise ValueError("FAQ questions must contain words.")
    vectors = encode_texts(texts)
    collection.upsert(
        ids=[item["id"] for item in records],
        documents=[item["text"] for item in records],
        embeddings=vectors,
        metadatas=[{
            "faq_id": item["faq"]["id"], "question": item["faq"]["question"],
            "answer": item["faq"]["answer"], "category": item["faq"]["category"],
        } for item in records],
    )
    if collection.count() != len(records):
        raise RuntimeError("The stored FAQ count does not match the source file.")
    collection.modify(metadata={"model": MODEL_NAME, "ready": True})
    return name, collection.count()


def open_index(faqs: list[dict]):
    from chromadb.errors import NotFoundError

    try:
        collection = get_client().get_collection(
            name=collection_name(faqs), embedding_function=None,
        )
    except NotFoundError as exc:
        raise RuntimeError("Index missing or data changed. Run: python build_index.py") from exc
    if collection.count() != len(index_records(faqs)) or not (collection.metadata or {}).get("ready"):
        raise RuntimeError("Index is incomplete. Run: python build_index.py")
    return collection
