import os
import faiss
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer

INDEX_PATH = os.path.join("data", "unstructured", "faiss.index")
CHUNKS_PATH = os.path.join("data", "unstructured", "chunks.pkl")

MODEL_NAME = "all-MiniLM-L6-v2"

def execute_vector_search(query: str, top_k: int = 3) -> list:
    """
    Performs semantic search over unstructured documents.
    Returns top-k relevant text chunks.
    """
    if not os.path.exists(INDEX_PATH) or not os.path.exists(CHUNKS_PATH):
        raise FileNotFoundError("Vector index not found. Run vector_index.py first.")

    with open(CHUNKS_PATH, "rb") as f:
        chunks = pickle.load(f)

    index = faiss.read_index(INDEX_PATH)
    model = SentenceTransformer(MODEL_NAME)

    query_vector = model.encode([query])
    _, indices = index.search(np.array(query_vector).astype("float32"), top_k)

    return [chunks[i] for i in indices[0]]
