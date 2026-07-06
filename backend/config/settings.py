import os

# Project Directories
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_DIR = os.path.dirname(BACKEND_DIR)

DATA_DIR = os.path.join(BACKEND_DIR, "data")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
DRAFTS_DIR = os.path.join(DATA_DIR, "drafts")
DB_PATH = os.path.join(BACKEND_DIR, "database", "chroma_db")

# Ensure directories exist
for folder in [DATA_DIR, UPLOAD_DIR, PROCESSED_DIR, DRAFTS_DIR, DB_PATH]:
    os.makedirs(folder, exist_ok=True)

# Database Configurations
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB_NAME = "nyayasetu"

# Tesseract OCR settings
# Fallback local path or path specified by user. If not set, pytesseract uses system path.
TESSERACT_CMD = os.getenv("TESSERACT_CMD", r"C:\Program Files\Tesseract-OCR\tesseract.exe")

# Model configurations
EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
CLASSIFIER_MODEL_NAME = "facebook/bart-large-mnli"
GENERATIVE_MODEL_NAME = "google/flan-t5-base"
RAG_MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
CLASSIFICATION_THRESHOLD = 0.20
RAG_TEMPERATURE = 0.2
RAG_MAX_NEW_TOKENS = 250
