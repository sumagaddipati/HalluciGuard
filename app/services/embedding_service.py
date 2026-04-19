from sentence_transformers import SentenceTransformer
import numpy as np

# 🔥 Load model once (global)
model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embeddings(text_list):
    """
    Generate normalized embeddings for FAISS
    """

    embeddings = model.encode(
        text_list,
        convert_to_numpy=True,   # ✅ numpy array
        normalize_embeddings=True  # 🔥 VERY IMPORTANT (cosine similarity)
    )

    return embeddings.astype("float32")  # ✅ FAISS compatible