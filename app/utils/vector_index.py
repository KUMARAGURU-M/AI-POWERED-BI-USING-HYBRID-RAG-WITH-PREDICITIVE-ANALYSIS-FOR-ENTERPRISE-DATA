import os
import faiss
import pickle
from sentence_transformers import SentenceTransformer

DATA_DIR = os.path.join("data", "unstructured")
INDEX_PATH = os.path.join(DATA_DIR, "faiss.index")
CHUNKS_PATH = os.path.join(DATA_DIR, "chunks.pkl")

MODEL_NAME = "all-MiniLM-L6-v2"

def build_vector_index():
    documents = []

    for file in os.listdir(DATA_DIR):
        if file.endswith(".txt"):
            with open(os.path.join(DATA_DIR, file), "r", encoding="utf-8") as f:
                text = f.read()
                chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
                documents.extend(chunks)

    if not documents:
        raise RuntimeError("No documents found for vector indexing.")

    model = SentenceTransformer(MODEL_NAME)
    embeddings = model.encode(documents)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    faiss.write_index(index, INDEX_PATH)

    with open(CHUNKS_PATH, "wb") as f:
        pickle.dump(documents, f)

    print("✅ Vector index built successfully.")

if __name__ == "__main__":
    build_vector_index()
