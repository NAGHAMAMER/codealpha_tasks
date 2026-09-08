from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FAQ_PATH = BASE_DIR / "data" / "faqs.json"
DB_PATH = BASE_DIR / "data" / "chroma"
MODEL_CACHE = BASE_DIR / "models"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
PIPELINE_VERSION = "sentence-aliases-v2"

# Starting values only; calibrate on labeled queries before release.
SIMILARITY_THRESHOLD = 0.60
MIN_SCORE_MARGIN = 0.04
MAX_QUERY_CHARACTERS = 500
