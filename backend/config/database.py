import chromadb
from pymongo import MongoClient
from backend.config.settings import MONGODB_URI, MONGODB_DB_NAME, DB_PATH

# Initialize MongoDB client
mongo_client = MongoClient(MONGODB_URI)
db = mongo_client[MONGODB_DB_NAME]

# Collections mapping
documents_col = db["documents"]
deadlines_col = db["deadlines"]

# Initialize ChromaDB persistent client
chroma_client = chromadb.PersistentClient(path=DB_PATH)

def get_mongo_db():
    return db

def get_chroma_client():
    return chroma_client
