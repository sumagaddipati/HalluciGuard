import numpy as np
from app.services.faiss_service import build_faiss_index

def retrieve_top_k(query_embedding, chunk_embeddings, chunks, k=3):

    index = build_faiss_index(chunk_embeddings)

    distances, indices = index.search(
        np.array([query_embedding]).astype("float32"), k
    )

    results = []

    for i, idx in enumerate(indices[0]):
        chunk = chunks[idx]

        similarity = 1 / (1 + distances[0][i])

        # 🔥 penalize long chunks
        length_penalty = len(chunk.split()) * 0.001
        final_score = similarity - length_penalty

        results.append((chunk, final_score))

    results = sorted(results, key=lambda x: x[1], reverse=True)

    return results