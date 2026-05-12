import threading
import torch
from sentence_transformers import SentenceTransformer
import chromadb
from dotenv import load_dotenv

load_dotenv()

CHROMA_PATH = r"chroma_db"
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma_client.get_or_create_collection(name="queryContext")
collection_lock = threading.Lock()

# Preload the sentence transformer model at startup
print("Loading sentence transformer model...")
model = SentenceTransformer('all-MiniLM-L6-v2')
print("Model loaded successfully!")


def retrieve_context(query):

    with collection_lock:
        # Use the preloaded model for encoding
        query_embedding = model.encode([query])
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=4
        )

    if not results or 'documents' not in results:
        raise RuntimeError("Failed to retrieve context from Chroma")

    return results['documents']