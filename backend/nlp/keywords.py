"""Extracts important legal and domain terms from document text."""
import re
from collections import Counter
from typing import List

LEGAL_VOCAB = {
    "agreement", "contract", "termination", "indemnification", "indemnify",
    "liability", "payment", "confidentiality", "confidential", "renewal",
    "jurisdiction", "governing", "arbitration", "warranty", "warranties",
    "deposit", "refundable", "breach", "default", "notice", "penalty",
    "damages", "intellectual", "property", "obligation", "proprietary",
    "force majeure", "non-compete", "non-disclosure", "dispute", "settlement",
    "compliance", "privacy", "data", "consent", "audit", "cure",
}

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "have", "will", "shall",
    "are", "not", "but", "any", "all", "such", "under", "may", "can", "was", "were",
    "been", "being", "their", "there", "which", "upon", "into", "more", "other",
    "than", "then", "also", "page", "each", "both", "made", "its", "his", "her",
}


def find_important_terms(text: str, top_n: int = 15) -> List[str]:
    if not text:
        return []
    lower = text.lower()
    found_legal = [term for term in sorted(LEGAL_VOCAB) if re.search(r"\b" + re.escape(term) + r"\b", lower)]

    words = re.findall(r"\b[a-z]{4,}\b", lower)
    counts = Counter(w for w in words if w not in STOPWORDS)
    extras = [w for w, _ in counts.most_common(top_n * 2) if w not in found_legal]

    result = found_legal[:top_n]
    for w in extras:
        if len(result) >= top_n:
            break
        result.append(w)
    return result
