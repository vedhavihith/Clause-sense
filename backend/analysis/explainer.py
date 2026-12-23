"""Builds a detailed, rule-based explanation for each clause."""
import re

# clause_type: (plain meaning, keywords, points to check)
CLAUSE_INFO = {
    "Premises and Term": ("Describes what is covered and how long the agreement lasts.",
        ["premises", "term of lease", "duration"],
        ["Are the start and end dates clearly stated?", "Is the property or subject described exactly?"]),
    "Payment": ("Sets out what must be paid, when, and on what conditions.",
        ["rent", "payment", "fee", "price", "deposit", "financial"],
        ["Are the amount and due date clear?", "What happens on late payment?", "When is money refunded?"]),
    "Termination": ("Says how and when the agreement can be ended.",
        ["termination", "default", "cancellation", "end date"],
        ["Can both sides end it on equal terms?", "How much notice is required?", "Is there time to fix a breach?"]),
    "Liability": ("Says who bears the loss if something goes wrong.",
        ["liable", "liability", "damages", "limitation"],
        ["Is there a maximum limit on liability?", "Are indirect losses excluded?"]),
    "Indemnification": ("One side promises to cover the other side's losses or legal claims.",
        ["indemnify", "indemnification", "hold harmless"],
        ["Is the duty mutual?", "Is it limited to your own fault?"]),
    "Confidentiality": ("States what information must be kept private.",
        ["confidential", "proprietary", "trade secret", "non-disclosure"],
        ["What exactly counts as confidential?", "How long does the duty last?"]),
    "Renewal": ("Says whether and how the agreement continues after it ends.",
        ["renew", "renewal"],
        ["Does it renew automatically?", "By when must you give notice to stop it?"]),
    "Governing Law": ("Says which law applies and where disputes are settled.",
        ["jurisdiction", "governing law", "arbitration", "court"],
        ["Is the location practical for you?", "Court or arbitration?"]),
    "Notice": ("Explains how one side must formally inform the other.",
        ["notice", "notification"],
        ["Which delivery methods are valid?", "How many days of notice are needed?"]),
    "Warranties": ("Promises that certain facts or quality standards are true.",
        ["warranty", "representation", "guarantee"],
        ["What is promised, and for how long?", "What is the remedy if the promise fails?"]),
    "Signatures": ("Records that the parties accept the agreement.",
        ["signature", "in witness whereof", "signed"],
        ["Have all parties signed and dated it?"]),
}

DEFAULT_INFO = ("A general provision that does not match a specific clause category.",
                [], ["Read it manually to see whether it creates any duty for you."])

DETAIL_PATTERNS = {
    "Amounts": r"(?:₹|\$|€|£|\bRs\.?|\bINR\b|\bUSD\b)\s?\d[\d,]*(?:\.\d+)?|\b\d+(?:\.\d+)?\s?%",
    "Time periods": r"\b\d+\s*(?:\([a-z\- ]+\)\s*)?(?:calendar\s+|business\s+)?(?:days?|weeks?|months?|years?)\b",
}


def explain_clause(clause: dict) -> dict:
    text = clause.get("text", "")
    lower = text.lower()
    clause_type = clause.get("clause_type", "General Clause")
    meaning, keywords, checks = CLAUSE_INFO.get(clause_type, DEFAULT_INFO)

    found = [k for k in keywords if re.search(r"\b" + re.escape(k) + r"\b", lower)]
    why_type = (f"Classified as {clause_type} because it mentions: {', '.join(found)}."
                if found else f"Classified as {clause_type}; no category keyword was found in the clause text.")

    factors = clause.get("risk_factors", [])
    level = clause.get("risk_level", "low")
    if factors:
        reasons = list(dict.fromkeys(f.get("reason", "Risk rule matched.") for f in factors if isinstance(f, dict)))
        why_risk = f"Rated {level.upper()} risk. " + " ".join(reasons)
    else:
        why_risk = ("Rated LOW risk because none of the risk rules matched. "
                    "This does not guarantee the clause is safe.")

    details = {}
    for label, pattern in DETAIL_PATTERNS.items():
        hits = list(dict.fromkeys(m.group(0).strip() for m in re.finditer(pattern, text, re.IGNORECASE)))
        if hits:
            details[label] = hits[:6]

    return {
        "plain_meaning": meaning,
        "why_type": why_type,
        "why_risk": why_risk,
        "key_details": details,
        "check_points": checks,
    }
