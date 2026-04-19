import re

# -----------------------------
# CLEAN TEXT
# -----------------------------
def clean_text(text):
    return text.strip().lower()


# -----------------------------
# SPLIT INTO SENTENCES
# -----------------------------
def split_sentences(text):
    sentences = re.split(r'[.?!]', text)
    return [s.strip() for s in sentences if len(s.strip()) > 5]


# -----------------------------
# SPLIT COMPOUND CLAIMS
# -----------------------------
def split_compound(sentence):
    parts = re.split(r'\band\b|,|;|\bbut\b|\bwhile\b', sentence)
    return [p.strip() for p in parts if len(p.strip()) > 5]


# -----------------------------
# REMOVE WEAK CLAIMS
# -----------------------------
def is_valid_claim(claim):
    words = claim.split()

    if len(words) < 4:
        return False

    # avoid generic phrases
    weak_phrases = ["this is", "it is", "there is", "there are"]
    if any(claim.startswith(w) for w in weak_phrases):
        return False

    return True


# -----------------------------
# MAIN FUNCTION
# -----------------------------
def extract_claims(answer):
    sentences = split_sentences(answer)

    claims = []

    for sentence in sentences:
        parts = split_compound(sentence)

        for part in parts:
            part = clean_text(part)

            if is_valid_claim(part):
                claims.append(part)

    return claims