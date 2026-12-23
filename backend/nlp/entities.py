"""Named entity extraction with character offsets and confidentiality tags."""
import re
from typing import List, Dict

PATTERNS = [
    ("MONEY", re.compile(r"(?:₹|\$|€|£|\bRs\.?|\bINR\b|\bUSD\b|\bEUR\b|\bGBP\b)\s?\d[\d,]*(?:\.\d+)?"), True),
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"), True),
    ("PHONE", re.compile(r"(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{3,5}\)?[\s\-]?)\d{3,5}[\s\-]?\d{4}\b"), True),
    ("DATE", re.compile(
        r"\b(?:\d{1,2}(?:st|nd|rd|th)?\s+"
        r"(?:January|February|March|April|May|June|July|August|September|October|November|December|"
        r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?,?\s+\d{4}|"
        r"(?:January|February|March|April|May|June|July|August|September|October|November|December|"
        r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}|"
        r"\d{4}-\d{2}-\d{2}|\d{1,2}[/\-]\d{1,2}[/\-]\d{4})\b",
        re.IGNORECASE,
    ), False),
    ("ORG", re.compile(
        r"\b[A-Z][A-Za-z0-9&\-]+(?:\s+[A-Z][A-Za-z0-9&\-]+){0,3}\s+"
        r"(?:Corp\.?|Corporation|Systems|Inc\.?|Ltd\.?|Limited|LLC|LLP|Pvt\.?\s*Ltd\.?|"
        r"Technologies|Solutions|Enterprises|Holdings|Bank|Group|Company|Associates)\b"
    ), True),
    ("GPE", re.compile(
        r"\b(?:India|Hyderabad|Bengaluru|Bangalore|Mumbai|Delhi|New Delhi|Chennai|Pune|Kolkata|"
        r"United States|USA|California|Delaware|New York|United Kingdom|UK|London|"
        r"Singapore|European Union|EU|Germany|France)\b"
    ), False),
]


def extract_entities_with_offsets(text: str) -> List[Dict]:
    if not text:
        return []

    entities = []
    seen = set()

    for label, pattern, confidential in PATTERNS:
        for m in pattern.finditer(text):
            val = m.group(0).strip()
            key = (val.lower(), label)
            if key in seen or len(val) < 2:
                continue
            seen.add(key)
            entities.append({
                "text": val,
                "label": label,
                "start": m.start(),
                "end": m.end(),
                "confidential": confidential,
            })

    entities.sort(key=lambda e: e["start"])
    return entities
