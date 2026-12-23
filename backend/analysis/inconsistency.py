"""Cross-clause inconsistency and conflict detector."""
import re
from typing import List, Dict


def _excerpt(text: str, max_len: int = 160) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= max_len else t[:max_len - 3].rstrip() + "..."


def detect_cross_clause_inconsistencies(clauses: List[Dict], full_text: str) -> List[Dict]:
    inconsistencies = []
    if not clauses:
        return inconsistencies

    immediate_term = None
    long_notice_clauses = []
    non_refundable_clauses = []

    for c in clauses:
        lower = (c.get("text") or "").lower()
        if "immediately terminate" in lower or "without notice" in lower:
            if not immediate_term:
                immediate_term = c
        nm = re.search(r"(?:notice\s+of\s+)?(\d+)\s*(?:\([a-z\- ]+\)\s*)?days?(?:\s+advance|\s+prior|\s+written)?\s*notice|notice\s+of\s+(\d+)\s*days?", lower)
        if nm:
            days = int(nm.group(1) or nm.group(2))
            if days >= 30:
                long_notice_clauses.append((c, days))
        if "non-refundable" in lower:
            non_refundable_clauses.append(c)

    # 1. Notice period mismatch: immediate exit vs long advance notice
    if immediate_term and long_notice_clauses:
        other, days = long_notice_clauses[0]
        if other.get("clause_id") != immediate_term.get("clause_id"):
            inconsistencies.append({
                "inconsistency_id": "INC_{:03d}".format(len(inconsistencies) + 1),
                "type": "Notice Period Mismatch",
                "severity": "High",
                "clause_1": {
                    "clause_id": immediate_term.get("clause_id"),
                    "heading": immediate_term.get("heading"),
                    "extracted_term": "0 days (immediate exit)",
                    "excerpt": _excerpt(immediate_term.get("text", "")),
                },
                "clause_2": {
                    "clause_id": other.get("clause_id"),
                    "heading": other.get("heading"),
                    "extracted_term": "{} days advance notice".format(days),
                    "excerpt": _excerpt(other.get("text", "")),
                },
                "explanation": (
                    "Clause [{}] permits immediate termination without prior notice, "
                    "whereas Clause [{}] requires {} days advance notice, creating a "
                    "conflicting exit window."
                ).format(immediate_term.get("clause_id"), other.get("clause_id"), days),
                "remedy": "Harmonize both provisions to a consistent notice window (recommended: 30 or 60 days).",
                "status": "Unresolved",
            })

    # 2. Non-refundable fee vs immediate termination forfeiture
    if non_refundable_clauses and immediate_term:
        nr = non_refundable_clauses[0]
        if nr.get("clause_id") != immediate_term.get("clause_id"):
            inconsistencies.append({
                "inconsistency_id": "INC_{:03d}".format(len(inconsistencies) + 1),
                "type": "Non-Refundable Fee vs Immediate Termination Forfeiture",
                "severity": "High",
                "clause_1": {
                    "clause_id": nr.get("clause_id"),
                    "heading": nr.get("heading"),
                    "extracted_term": "Non-Refundable Payment",
                    "excerpt": _excerpt(nr.get("text", "")),
                },
                "clause_2": {
                    "clause_id": immediate_term.get("clause_id"),
                    "heading": immediate_term.get("heading"),
                    "extracted_term": "Immediate Termination",
                    "excerpt": _excerpt(immediate_term.get("text", "")),
                },
                "explanation": (
                    "Clause [{}] labels upfront fees non-refundable while Clause [{}] "
                    "allows immediate termination without notice or cure period, risking "
                    "unfair forfeiture of unearned payments."
                ).format(nr.get("clause_id"), immediate_term.get("clause_id")),
                "remedy": "Add a pro-rata refund obligation for unearned fees upon early termination without fault.",
                "status": "Unresolved",
            })

    # 3. Conflicting liability concepts (unlimited vs cap)
    unlim = next((c for c in clauses if "unlimited liability" in (c.get("text") or "").lower()), None)
    capped = next((c for c in clauses if re.search(r"liability\s+(?:shall\s+be\s+)?(?:capped|limited)", (c.get("text") or "").lower())), None)
    if unlim and capped and unlim.get("clause_id") != capped.get("clause_id"):
        inconsistencies.append({
            "inconsistency_id": "INC_{:03d}".format(len(inconsistencies) + 1),
            "type": "Conflicting Liability Cap Provisions",
            "severity": "Medium",
            "clause_1": {
                "clause_id": unlim.get("clause_id"),
                "heading": unlim.get("heading"),
                "extracted_term": "Unlimited Liability",
                "excerpt": _excerpt(unlim.get("text", "")),
            },
            "clause_2": {
                "clause_id": capped.get("clause_id"),
                "heading": capped.get("heading"),
                "extracted_term": "Limited / Capped Liability",
                "excerpt": _excerpt(capped.get("text", "")),
            },
            "explanation": (
                "Clause [{}] states unlimited liability while Clause [{}] introduces a cap or limitation."
            ).format(unlim.get("clause_id"), capped.get("clause_id")),
            "remedy": "Explicitly state which liability provision controls and align carve-outs.",
            "status": "Unresolved",
        })

    return inconsistencies
