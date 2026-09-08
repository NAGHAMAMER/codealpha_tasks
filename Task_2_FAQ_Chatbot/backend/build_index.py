from settings import FAQ_PATH
from services.faq_data import load_faqs
from services.vector_store import build_index


if __name__ == "__main__":
    faqs = load_faqs(FAQ_PATH)
    print(f"FAQs loaded: {len(faqs)}", flush=True)
    print("Building or opening the local index. The first run may download the model.", flush=True)
    name, count = build_index(faqs)
    print(f"Collection: {name}")
    print(f"Question phrasings indexed: {count} ({len(faqs)} FAQs)")
