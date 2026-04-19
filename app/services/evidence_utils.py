import re

# -----------------------------
# CLEAN TEXT
# -----------------------------
def clean_text_basic(text):
    return re.sub(r'[^a-z0-9\s]', '', text.lower())


# -----------------------------
# BEST SENTENCE EXTRACTION (IMPROVED)
# -----------------------------
def extract_best_sentence(claim, chunk):
    sentences = re.split(r'[.?!]', chunk)

    claim_words = set(clean_text_basic(claim).split())

    best_sentence = ""
    best_score = 0

    for sentence in sentences:
        sentence_words = set(clean_text_basic(sentence).split())

        if not sentence_words:
            continue

        overlap = len(claim_words & sentence_words)

        # 🔥 prefer shorter sentences
        length_penalty = len(sentence_words) * 0.01

        score = overlap - length_penalty

        if score > best_score:
            best_score = score
            best_sentence = sentence.strip()

    return best_sentence if best_sentence else chunk[:120]


# -----------------------------
# LIMIT WORDS (STRICT)
# -----------------------------
def limit_words(text, max_words=20):
    words = text.split()

    if len(words) <= max_words:
        return text.strip()

    trimmed = words[:max_words]

    # 🔥 remove bad ending words
    while trimmed and trimmed[-1].lower() in {"and", "or", "the", "a", "of"}:
        trimmed.pop()

    return " ".join(trimmed).strip() + "..."