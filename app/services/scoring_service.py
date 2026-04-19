import re

# -----------------------------
# CLEAN TEXT
# -----------------------------
def clean_text(text):
    return re.sub(r'[^a-z0-9\s]', '', text.lower())


# -----------------------------
# STOPWORDS
# -----------------------------
STOPWORDS = {
    "the", "is", "in", "at", "of", "and", "a", "an", "to", "it", "was"
}

def remove_stopwords(words):
    return [w for w in words if w not in STOPWORDS]


# -----------------------------
# KEYWORD OVERLAP
# -----------------------------
def keyword_overlap(claim, evidence):
    c = set(remove_stopwords(clean_text(claim).split()))
    e = set(remove_stopwords(clean_text(evidence).split()))

    if not c:
        return 0

    return len(c.intersection(e)) / len(c)


# -----------------------------
# NUMBER CHECK
# -----------------------------
def detect_number_mismatch(claim, evidence):
    c_nums = re.findall(r'\d+', claim)
    e_nums = re.findall(r'\d+', evidence)

    if not c_nums or not e_nums:
        return False

    return c_nums != e_nums


# -----------------------------
# NEGATION
# -----------------------------
def strong_negation_mismatch(claim, evidence):
    neg = ["not", "no", "never", "none"]
    return any(w in claim.lower() for w in neg) != any(w in evidence.lower() for w in neg)


# -----------------------------
# CONTRADICTION
# -----------------------------
def detect_contradiction(claim, evidence):
    opposites = [
        ("increase", "decrease"),
        ("more", "less"),
        ("high", "low"),
        ("before", "after")
    ]

    c = claim.lower()
    e = evidence.lower()

    for a, b in opposites:
        if (a in c and b in e) or (b in c and a in e):
            return True

    return False


# -----------------------------
# MATCHES
# -----------------------------
def is_substring_match(claim, evidence):
    return clean_text(claim) in clean_text(evidence)


def is_soft_match(claim, evidence):
    pairs = [
        ("reduce", "less"),
        ("decrease", "less"),
        ("increase", "more"),
    ]

    c = clean_text(claim)
    e = clean_text(evidence)

    return any((a in c and b in e) or (b in c and a in e) for a, b in pairs)


# -----------------------------
# IMPORTANCE
# -----------------------------
def claim_importance(claim):
    if any(ch.isdigit() for ch in claim):
        return 1.0
    if len(claim.split()) <= 6:
        return 0.9
    return 0.7

def semantic_contradiction(similarity_score, overlap_score):
    """
    High semantic similarity but low keyword overlap
    often means contradiction or misleading claim
    """
    if similarity_score > 0.75 and overlap_score < 0.3:
        return True
    return False

# -----------------------------
# CLASSIFIER
# -----------------------------
def classify_claim(similarity_score, claim, evidence):

    overlap = keyword_overlap(claim, evidence)
    overlap = keyword_overlap(claim, evidence)

# 🔥 NEW: semantic contradiction
    if semantic_contradiction(similarity_score, overlap):
        return "hallucinated", 0.2, "contradicted"

    # -----------------------------
    # PERFECT / SOFT MATCH
    # -----------------------------
    if is_substring_match(claim, evidence):
        return "grounded", 0.95, "supported"

    if is_soft_match(claim, evidence):
        return "grounded", 0.9, "supported"

    # -----------------------------
    # HARD FAILS
    # -----------------------------
    if strong_negation_mismatch(claim, evidence):
        return "hallucinated", 0.1, "contradicted"

    if detect_number_mismatch(claim, evidence):
        return "hallucinated", 0.1, "contradicted"

    if detect_contradiction(claim, evidence) and similarity_score > 0.5:
        return "hallucinated", 0.1, "contradicted"

    if similarity_score < 0.2:
        return "hallucinated", 0.1, "unsupported"

    # -----------------------------
    # STRONG MATCH
    # -----------------------------
    if overlap > 0.6 and similarity_score > 0.6:
        return "grounded", 0.9, "supported"

    # -----------------------------
    # SEMANTIC AGREEMENT
    # -----------------------------
    agreement = (0.7 * similarity_score) + (0.3 * overlap)

    if agreement > 0.8:
        return "grounded", 0.9, "supported"

    if agreement < 0.3:
        return "hallucinated", 0.1, "unsupported"

    # -----------------------------
    # PARTIAL
    # -----------------------------
    if agreement > 0.45:
        return "partial", 0.6, "partial"

    return "hallucinated", 0.3, "unsupported"