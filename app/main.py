from fastapi import FastAPI
from app.utils.text_splitter import split_document
from app.services.embedding_service import get_embeddings
from app.services.retrieval_service import retrieve_top_k
from app.services.claim_service import extract_claims
from app.services.scoring_service import classify_claim, claim_importance
from app.services.evidence_utils import extract_best_sentence, limit_words

app = FastAPI()

# -----------------------------
# CONFIG
# -----------------------------
MAX_DOC_WORDS = 2000
MAX_ANSWER_WORDS = 300
MAX_CHUNKS = 100


# -----------------------------
# HELPERS
# -----------------------------
def limit_text_by_words(text, max_words):
    words = text.split()
    if len(words) <= max_words:
        return text, len(words), False
    return " ".join(words[:max_words]), len(words), True


def normalize_text(text):
    return " ".join(text.lower().split())


# -----------------------------
# ROOT
# -----------------------------
@app.get("/")
def home():
    return {"message": "HalluciGuard API is running 🚀"}


# -----------------------------
# MAIN API
# -----------------------------
@app.post("/evaluate")
def evaluate(data: dict):
    document = data.get("document", "")
    answer = data.get("answer", "")

    if not document or not answer:
        return {"error": "Both 'document' and 'answer' are required"}

    # 🔥 LIMIT INPUT
    document, doc_len, doc_trimmed = limit_text_by_words(document, MAX_DOC_WORDS)
    answer, ans_len, ans_trimmed = limit_text_by_words(answer, MAX_ANSWER_WORDS)

    # -----------------------------
    # SPLIT DOCUMENT
    # -----------------------------
    chunks = split_document(document)
    chunks = [c for c in chunks if len(c.split()) > 5][:MAX_CHUNKS]

    chunk_embeddings = get_embeddings(chunks)

    # -----------------------------
    # CLAIM EXTRACTION
    # -----------------------------
    claims = extract_claims(answer)

    results = []

    for claim in claims:
        claim = claim.strip()

        if len(claim.split()) < 4:
            continue

        # -----------------------------
        # EMBEDDING
        # -----------------------------
        claim_embedding = get_embeddings([claim])[0]

        top_chunks = retrieve_top_k(
            claim_embedding,
            chunk_embeddings,
            chunks
        )

        if not top_chunks:
            continue

        # -----------------------------
        # 🔥 MULTI-EVIDENCE
        # -----------------------------
        top_k = top_chunks[:3]

        if len(top_k) == 1:
            combined_text = top_k[0][0]
            avg_score = top_k[0][1]
        else:
            combined_text = " ".join([chunk for chunk, _ in top_k])
            avg_score = sum([score for _, score in top_k]) / len(top_k)

        # -----------------------------
        # 🔥 BEST EVIDENCE (CLEAN)
        # -----------------------------
        best_chunk, _ = top_k[0]

        try:
            best_evidence = extract_best_sentence(claim, best_chunk)
        except:
            best_evidence = best_chunk

        best_evidence = limit_words(best_evidence, 20)

        # -----------------------------
        # CLEAN EVIDENCE LIST
        # -----------------------------
        seen = set()
        evidence_list = []

        for chunk, _ in top_k:
            try:
                refined = extract_best_sentence(claim, chunk)
            except:
                refined = chunk

            refined = limit_words(refined, 20)

            key = normalize_text(refined)

            if key not in seen:
                seen.add(key)
                evidence_list.append(refined)

        # -----------------------------
        # 🔥 CLASSIFICATION
        # -----------------------------
        status, confidence, reason = classify_claim(
            avg_score,
            claim,
            best_evidence
        )

        # -----------------------------
        # 🔥 EXPLANATION (SMART)
        # -----------------------------
        if status == "hallucinated":
            if reason == "contradicted":
                explanation = f"The claim contradicts the document. Evidence: '{best_evidence}'."
            else:
                explanation = "The claim is not supported by the document."

        elif status == "partial":
            explanation = f"The claim is partially supported. Evidence: '{best_evidence}'."

        else:
            explanation = f"The claim is supported by the document. Evidence: '{best_evidence}'."

        # -----------------------------
        # STORE RESULT
        # -----------------------------
        results.append({
            "claim": claim,
            "status": status,
            "confidence": round(float(confidence), 2),
            "reason": reason,
            "evidence": evidence_list,
            "explanation": explanation
        })

    # -----------------------------
    # EDGE CASE
    # -----------------------------
    if not results:
        return {
            "overall_status": "no_claims",
            "confidence": 0,
            "claims": [],
            "hallucination_type": "unknown"
        }

    # -----------------------------
    # 🔥 WEIGHTED OVERALL SCORE
    # -----------------------------
    weighted_sum = 0
    total_weight = 0

    for c in results:
        weight = claim_importance(c["claim"])
        weighted_sum += c["confidence"] * weight
        total_weight += weight

    overall_score = round(weighted_sum / total_weight, 2)

    if overall_score > 0.75:
        overall_status = "grounded"
    elif overall_score > 0.4:
        overall_status = "partial"
    else:
        overall_status = "hallucinated"

    # -----------------------------
    # TYPE
    # -----------------------------
    hallucination_type = "none"

    if any(c["status"] == "hallucinated" for c in results):
        hallucination_type = "fabrication"
    elif any(c["status"] == "partial" for c in results):
        hallucination_type = "misinterpretation"
    elif all(c["status"] == "grounded" for c in results):
        hallucination_type = "grounded"
    
    
    # -----------------------------
# 📊 METRICS
# -----------------------------
    total = len(results)

    grounded_count = sum(1 for c in results if c["status"] == "grounded")
    partial_count = sum(1 for c in results if c["status"] == "partial")
    hallucinated_count = sum(1 for c in results if c["status"] == "hallucinated")

    accuracy = round(grounded_count / total, 2) if total > 0 else 0

    # -----------------------------
    # FINAL RESPONSE
    # -----------------------------
    return {
    "overall_status": overall_status,
    "confidence": overall_score,
    "claims": results,
    "hallucination_type": hallucination_type,
    "meta": {
        "document_words": doc_len,
        "answer_words": ans_len,
        "document_trimmed": doc_trimmed,
        "answer_trimmed": ans_trimmed
    },
    "metrics": {
        "total_claims": total,
        "grounded": grounded_count,
        "partial": partial_count,
        "hallucinated": hallucinated_count,
        "accuracy": accuracy
    }
}
    