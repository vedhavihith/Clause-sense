"""Rule-based legal document classifier and taxonomy detector."""
import re
from typing import Dict

LEGAL_SIGNALS = [
    "agreement", "contract", "hereby", "hereinafter", "whereas", "indemnify",
    "indemnification", "liability", "termination", "governing law", "jurisdiction",
    "confidential", "non-disclosure", "arbitration", "breach", "in witness whereof",
    "party", "parties", "obligations", "warranties",
]

CATEGORY_PATTERNS = [
    ("Mutual Non-Disclosure & Services Agreement", ["non-disclosure", "nda", "confidential", "services"]),
    ("Non-Disclosure Agreement (NDA)", ["non-disclosure", "confidential information", "receiving party", "disclosing party"]),
    ("Employment Agreement", ["employment", "employee", "employer", "salary", "probation", "severance"]),
    ("Lease / Rental Agreement", ["lease", "landlord", "tenant", "premises", "monthly rent", "security deposit"]),
    ("Master Services Agreement (MSA)", ["services agreement", "deliverables", "statement of work", "contractor", "client"]),
    ("Software License / SaaS Agreement", ["license", "software", "subscription", "saas", "intellectual property"]),
    ("Partnership / Shareholder Agreement", ["partnership", "shareholder", "equity", "voting rights", "dividend"]),
    ("Vendor / Procurement Contract", ["vendor", "supplier", "purchase order", "invoice", "delivery"]),
]


def classify_document(text: str) -> Dict:
    lower = (text or "").lower()
    hits = sum(1 for kw in LEGAL_SIGNALS if re.search(r"\b" + re.escape(kw) + r"\b", lower))
    is_legal = hits >= 3

    best_category = "General Document"
    best_score = 0
    if is_legal:
        best_category = "Commercial Contract"
        for category, kws in CATEGORY_PATTERNS:
            score = sum(1 for k in kws if k in lower)
            if score > best_score:
                best_score = score
                best_category = category

    confidence = min(0.98, 0.55 + hits * 0.04) if is_legal else max(0.55, 0.90 - hits * 0.10)
    return {
        "is_legal": is_legal,
        "document_type": "Legal Document" if is_legal else "General Document",
        "category": best_category,
        "confidence": round(confidence, 2),
    }
