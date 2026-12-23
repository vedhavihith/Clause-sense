"""Rule-based clause classification and risk scoring."""
import re
from typing import Dict, List

CLAUSE_TYPE_KEYWORDS = [
    ("Indemnification", ["indemnify", "indemnification", "hold harmless"]),
    ("Liability", ["unlimited liability", "liability", "liable", "damages", "limitation"]),
    ("Termination", ["termination", "terminate", "default", "cancellation", "end date"]),
    ("Renewal", ["automatically renew", "renewal", "renew"]),
    ("Confidentiality", ["confidential", "proprietary", "trade secret", "non-disclosure"]),
    ("Governing Law", ["governing law", "jurisdiction", "arbitration", "court"]),
    ("Payment", ["rent", "payment", "fee", "price", "deposit", "non-refundable", "financial"]),
    ("Warranties", ["warranty", "representation", "guarantee"]),
    ("Notice", ["notice", "notification"]),
    ("Signatures", ["signature", "in witness whereof", "signed"]),
    ("Premises and Term", ["premises", "term of lease", "term of this agreement", "duration"]),
]

RISK_RULES = [
    ("high", "strictly non-refundable",
     "Deems payments non-refundable regardless of default or early cancellation.",
     "Request pro-rata refund terms in the event of early termination by the counterparty."),
    ("high", "non-refundable",
     "Restricts refundability of upfront fees or deposits.",
     "Clarify conditions under which unearned amounts must be refunded."),
    ("high", "immediately terminate",
     "Allows immediate termination without prior notice or opportunity to cure default.",
     "Insist on a minimum 30-day written notice and cure period prior to termination."),
    ("high", "without cure period",
     "Removes the cure window to fix an alleged breach before termination.",
     "Add a reasonable cure period (e.g., 15–30 days) after written notice of breach."),
    ("high", "unlimited liability",
     "Assigns unlimited financial exposure without a monetary cap.",
     "Negotiate a liability cap equal to 12 months of contract fees."),
    ("high", "sole discretion",
     "Grants unilateral decision-making power without objective standards.",
     "Require consent not to be unreasonably withheld, conditioned, or delayed."),
    ("high", "automatically renew",
     "Automatic contract renewal with potential lock-in if cancellation notice is missed.",
     "Set a calendar reminder and negotiate a shorter 30-day opt-out notice window."),
    ("high", "indemnify and hold harmless",
     "Shifts third-party legal claims and losses onto one party.",
     "Ensure indemnification is mutual and limited to fault or breach."),
    ("medium", "exclusive jurisdiction",
     "Restricts dispute venue to a specific court or city.",
     "Ensure chosen jurisdiction is practical or select neutral arbitration."),
    ("medium", "liquidated damages",
     "Sets predetermined damages for breach, which may be punitive if excessive.",
     "Confirm the figure is a genuine pre-estimate of loss."),
    ("medium", "non-compete",
     "Restricts competitive activity during or after the contract term.",
     "Check enforceability under local law (e.g., Indian Contract Act Section 27)."),
    ("medium", "waiver",
     "Waives legal rights or remedies.",
     "Verify the waiver is narrowly scoped and does not forfeit core statutory rights."),
    ("medium", "penalty",
     "Imposes a punitive financial charge upon breach or delay.",
     "Cap penalties and align them with actual proven losses."),
]


def classify_clause_type(text: str) -> str:
    lower = (text or "").lower()
    for label, keywords in CLAUSE_TYPE_KEYWORDS:
        if any(re.search(r"\b" + re.escape(kw) + r"\b", lower) for kw in keywords):
            return label
    return "General Clause"


def evaluate_clause_and_sentences_risk(clause: Dict) -> Dict:
    enriched = dict(clause)
    text = enriched.get("text", "")
    lower = text.lower()

    enriched["clause_type"] = classify_clause_type(text)

    risk_factors = []  # type: List[Dict]
    highest = "low"
    rank = {"low": 0, "medium": 1, "high": 2}

    for level, phrase, reason, suggestion in RISK_RULES:
        if phrase in lower:
            risk_factors.append({
                "risk_level": level,
                "matched_phrase": phrase,
                "reason": reason,
                "suggestion": suggestion,
            })
            if rank[level] > rank[highest]:
                highest = level

    enriched["risk_level"] = highest
    enriched["risk_factors"] = risk_factors
    return enriched
