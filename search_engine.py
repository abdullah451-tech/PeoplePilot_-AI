import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

with open(OUTPUT_DIR / "all_chunks.json", "r", encoding="utf-8") as file:
    all_chunks = json.load(file)

embeddings = np.load(OUTPUT_DIR / "embeddings.npy")

if len(all_chunks) != len(embeddings):
    raise ValueError("Chunks and embeddings count mismatch.")

def search_hr_documents(question, top_k=3):
    question_embedding = embedding_model.encode([question])

    similarities = cosine_similarity(
        question_embedding,
        embeddings
    )[0]

    top_indices = np.argsort(similarities)[::-1][:top_k]

    results = []

    for index in top_indices:
        results.append({
            "source": all_chunks[index]["source"],
            "chunk_number": all_chunks[index]["chunk_number"],
            "text": all_chunks[index]["text"],
            "similarity": float(similarities[index])
        })

    return results