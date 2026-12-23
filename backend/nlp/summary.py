"""Extractive document summarizer and key-point generator."""
import re
from typing import Dict

KEY_POINT_SIGNALS = [
    "non-refundable", "immediately terminate", "unlimited liability",
    "automatically renew", "exclusive jurisdiction", "indemnify",
    "confidential", "security deposit", "notice", "penalty", "expire",
    "expires", "termination", "arbitration",
]


def generate_summary(text: str, document_type: str = "General Document") -> Dict:
    clean = re.sub(r"\[PAGE\s+\d+\]", " ", text or "")
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", clean) if len(s.strip()) > 25]

    if not sentences:
        return {
            "summary": "This {} contains limited extractable prose.".format(document_type),
            "key_points": [],
        }

    scored = []
    for idx, sent in enumerate(sentences):
        lower = sent.lower()
        score = sum(2 for kw in KEY_POINT_SIGNALS if kw in lower)
        if idx < 2:
            score += 1
        scored.append((score, idx, sent))

    top_summary = sorted(scored, key=lambda x: (-x[0], x[1]))[:3]
    top_summary.sort(key=lambda x: x[1])
    summary = " ".join(s for _, _, s in top_summary)
    if len(summary) > 550:
        summary = summary[:547].rstrip() + "..."

    key_points = []
    for score, _, sent in sorted(scored, key=lambda x: (-x[0], x[1])):
        if score <= 0 and len(key_points) >= 2:
            break
        trimmed = sent if len(sent) <= 180 else sent[:177].rstrip() + "..."
        if trimmed not in key_points:
            key_points.append(trimmed)
        if len(key_points) >= 4:
            break

    return {
        "summary": summary,
        "key_points": key_points,
    }
