import os
from app.services.scoring_service import clean_text

# -----------------------------
# OPTIONAL LLM (DISABLED SAFELY)
# -----------------------------
USE_LLM = False  # 🔥 toggle later if needed


# -----------------------------
# RULE-BASED EXPLANATION
# -----------------------------
def generate_explanation(claim, evidence, status, similarity_score):

    claim_clean = clean_text(claim)
    evidence_clean = clean_text(evidence)

    claim_words = claim_clean.split()
    evidence_words = evidence_clean.split()

    same_words = set(claim_words) == set(evidence_words)

    negations = ["not", "no", "never", "none", "n't"]
    has_negation = any(word in claim_clean for word in negations)

    if status == "grounded":
        return f"The claim is correct and supported by the document: '{evidence}'."

    if status == "hallucinated":

        if has_negation:
            return f"The claim contradicts the document due to negation. The document states '{evidence}'."

        if same_words:
            return f"The claim uses similar words but reverses the relationship. The document says '{evidence}'."

        if similarity_score < 0.4:
            return "The claim is not found or unrelated to the document."

        return f"The claim is incorrect. The document states '{evidence}', which does not match the claim."

    if status == "partial":
        return f"The claim is partially correct. Some parts match the document, but others are incorrect. Evidence: '{evidence}'."

    return "Explanation not available."


# -----------------------------
# LLM EXPLANATION (SAFE FALLBACK)
# -----------------------------
def generate_explanation_llm(claim, evidence, status):

    # 🔥 ALWAYS fallback for now
    return generate_explanation(claim, evidence, status, 0.5)


# -----------------------------
# LLM VERIFY (DISABLED)
# -----------------------------
def llm_verify_claim(claim, evidence):
    return None