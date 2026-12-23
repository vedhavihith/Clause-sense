"""Jurisdiction-aware statutory compliance checker."""
from typing import List, Dict

LEGAL_SOURCE_REGISTRY = {
    "India": {
        "framework_name": "Indian Legal Framework (Indian Contract Act 1872 & DPDP Act 2023)",
        "governing_body": "Ministry of Law & Justice / MeitY, Government of India",
        "rules": [
            {
                "finding_id": "IND_ICA_S74",
                "statute": "Indian Contract Act, 1872",
                "section": "Section 74",
                "title": "Compensation for Breach where Penalty Stipulated",
                "official_url": "https://www.indiacode.nic.in/handle/123456789/2187",
                "triggers": ["strictly non-refundable", "non-refundable", "penalty"],
                "legal_rationale": "Under Section 74 of the Indian Contract Act 1872, courts award only reasonable compensation representing actual proven loss rather than arbitrary forfeiture penalties.",
                "recommended_amendment": "Ensure liquidated damages reflect a genuine pre-estimate of loss and provide pro-rata refund upon early termination.",
                "pass_quote": "No arbitrary penalty or non-refundable forfeiture language detected.",
            },
            {
                "finding_id": "IND_ICA_S27",
                "statute": "Indian Contract Act, 1872",
                "section": "Section 27",
                "title": "Agreement in Restraint of Trade Void",
                "official_url": "https://www.indiacode.nic.in/handle/123456789/2187",
                "triggers": ["non-compete", "restraint of trade", "shall not engage in any competing"],
                "legal_rationale": "Post-termination non-compete restraints are generally void in India under Section 27 of the Indian Contract Act.",
                "recommended_amendment": "Remove post-termination non-compete clauses and rely on confidentiality and IP protection.",
                "pass_quote": "No prohibited post-termination non-compete restraint language detected.",
            },
            {
                "finding_id": "IND_DPDP_S05",
                "statute": "Digital Personal Data Protection Act, 2023",
                "section": "Sections 5 & 6",
                "title": "Notice and Consent for Personal Data Processing",
                "official_url": "https://www.meity.gov.in/content/digital-personal-data-protection-act-2023",
                "triggers": ["sell personal data", "unrestricted sharing of personal data", "without consent"],
                "legal_rationale": "DPDP Act 2023 requires clear notice and free, specific, informed consent prior to processing personal data.",
                "recommended_amendment": "Include explicit data processing notice, consent, and retention terms.",
                "pass_quote": "No unlawful personal data processing clauses identified.",
            },
            {
                "finding_id": "IND_ICA_S28",
                "statute": "Indian Contract Act, 1872",
                "section": "Section 28",
                "title": "Agreements in Restraint of Legal Proceedings Void",
                "official_url": "https://www.indiacode.nic.in/handle/123456789/2187",
                "triggers": ["waive all rights to legal action", "barred from approaching any court"],
                "legal_rationale": "Provisions that absolutely restrict a party from enforcing contractual rights through ordinary legal proceedings are void.",
                "recommended_amendment": "Preserve access to competent courts or a mutually agreed arbitration forum.",
                "pass_quote": "No absolute bar on legal proceedings detected.",
            },
        ],
    },
    "US-CA": {
        "framework_name": "California Commercial & Privacy Law Framework",
        "governing_body": "California Legislature / CPPA",
        "rules": [
            {
                "finding_id": "US_CA_BPC_16600",
                "statute": "CA Bus. & Prof. Code",
                "section": "Section 16600",
                "title": "Non-Compete Agreements Void",
                "official_url": "https://leginfo.legislature.ca.gov/",
                "triggers": ["non-compete", "restraint of trade"],
                "legal_rationale": "California voids almost all non-compete covenants restraining lawful profession, trade, or business.",
                "recommended_amendment": "Remove non-compete language and limit protections to trade secrets.",
                "pass_quote": "No non-compete restraint language detected.",
            },
            {
                "finding_id": "US_CA_CC_1671",
                "statute": "CA Civil Code",
                "section": "Section 1671",
                "title": "Liquidated Damages Reasonableness",
                "official_url": "https://leginfo.legislature.ca.gov/",
                "triggers": ["strictly non-refundable", "penalty", "unlimited liability"],
                "legal_rationale": "Liquidated damages or forfeitures must be reasonable under the circumstances existing when the contract was made.",
                "recommended_amendment": "Tie charges to reasonable pre-estimated damages and cap liability.",
                "pass_quote": "No unreasonable penalty language flagged.",
            },
        ],
    },
    "UK-EU": {
        "framework_name": "UK / EU Contract & GDPR Baseline",
        "governing_body": "UK Parliament / European Data Protection Board",
        "rules": [
            {
                "finding_id": "UK_UCTA_1977",
                "statute": "Unfair Contract Terms Act 1977",
                "section": "Section 2 & 3",
                "title": "Reasonableness of Liability Clauses",
                "official_url": "https://www.legislation.gov.uk/ukpga/1977/50",
                "triggers": ["unlimited liability", "immediately terminate"],
                "legal_rationale": "Broad exclusions or one-sided termination terms must satisfy a statutory reasonableness test.",
                "recommended_amendment": "Add balanced notice, cure periods, and reciprocal liability caps.",
                "pass_quote": "No clearly unreasonable liability exclusion detected.",
            },
            {
                "finding_id": "EU_GDPR_ART6",
                "statute": "GDPR",
                "section": "Article 6",
                "title": "Lawfulness of Processing",
                "official_url": "https://gdpr-info.eu/art-6-gdpr/",
                "triggers": ["sell personal data", "without consent"],
                "legal_rationale": "Personal data processing requires a valid lawful basis such as consent or contractual necessity.",
                "recommended_amendment": "Add a GDPR Data Processing Addendum specifying lawful basis and data subject rights.",
                "pass_quote": "No unlawful personal data clause flagged.",
            },
        ],
    },
    "International": {
        "framework_name": "UNIDROIT / International Commercial Principles",
        "governing_body": "UNIDROIT / ICC",
        "rules": [
            {
                "finding_id": "INT_UNIDROIT_74",
                "statute": "UNIDROIT Principles",
                "section": "Article 7.4.13",
                "title": "Agreed Payment for Non-Performance",
                "official_url": "https://www.unidroit.org/",
                "triggers": ["strictly non-refundable", "penalty"],
                "legal_rationale": "Grossly excessive agreed payments for non-performance may be reduced to a reasonable amount.",
                "recommended_amendment": "Include proportionate refund and cure mechanisms.",
                "pass_quote": "No excessive forfeiture clause flagged.",
            },
            {
                "finding_id": "INT_UNIDROIT_71",
                "statute": "UNIDROIT Principles",
                "section": "Article 7.3.1",
                "title": "Right to Terminate for Fundamental Non-Performance",
                "official_url": "https://www.unidroit.org/",
                "triggers": ["immediately terminate", "without cure period"],
                "legal_rationale": "Termination should be linked to fundamental non-performance with appropriate notice.",
                "recommended_amendment": "Require written notice and a cure period before termination.",
                "pass_quote": "No unilateral instant-termination concern flagged.",
            },
        ],
    },
}


def check_jurisdiction_compliance(
    clauses: List[Dict],
    full_text: str,
    jurisdiction: str = "India",
) -> Dict:
    j_key = jurisdiction if jurisdiction in LEGAL_SOURCE_REGISTRY else "India"
    framework = LEGAL_SOURCE_REGISTRY[j_key]
    rules = framework["rules"]

    findings = []
    concerns = 0

    for rule in rules:
        matched_clause = None
        matched_phrase = ""
        for c in clauses:
            lower = (c.get("text") or "").lower()
            for trig in rule["triggers"]:
                if trig in lower:
                    matched_clause = c
                    matched_phrase = trig
                    break
            if matched_clause:
                break

        if not matched_clause and full_text:
            lower_full = full_text.lower()
            for trig in rule["triggers"]:
                if trig in lower_full:
                    matched_phrase = trig
                    break

        if matched_clause or matched_phrase:
            concerns += 1
            quote = (matched_clause.get("text", "") if matched_clause else full_text)[:220]
            findings.append({
                "finding_id": rule["finding_id"],
                "statute": rule["statute"],
                "section": rule["section"],
                "title": rule["title"],
                "official_url": rule["official_url"],
                "status": "Potential Concern",
                "clause_id": matched_clause.get("clause_id", "DOC") if matched_clause else "DOC",
                "clause_heading": matched_clause.get("heading", "Document Text") if matched_clause else "Document Text",
                "matched_phrase": matched_phrase,
                "document_quote": quote,
                "legal_rationale": rule["legal_rationale"],
                "recommended_amendment": rule["recommended_amendment"],
            })
        else:
            findings.append({
                "finding_id": rule["finding_id"],
                "statute": rule["statute"],
                "section": rule["section"],
                "title": rule["title"],
                "official_url": rule["official_url"],
                "status": "Compliant",
                "clause_id": "PASSED",
                "clause_heading": "Statutory Standard Satisfied",
                "matched_phrase": "",
                "document_quote": rule["pass_quote"],
                "legal_rationale": "Provision checked under {} ({}).".format(rule["statute"], rule["section"]),
                "recommended_amendment": "No amendment required.",
            })

    total = len(rules)
    score = int(round(((total - concerns) / float(max(1, total))) * 100))

    return {
        "jurisdiction": j_key,
        "jurisdiction_name": framework["framework_name"],
        "governing_body": framework["governing_body"],
        "compliance_score": score,
        "total_provisions_checked": total,
        "concerns_flagged": concerns,
        "findings": findings,
        "disclaimer": (
            "Decision Support Disclaimer: Clause Sense provides automated explainable "
            "legal intelligence and does not constitute formal legal advice."
        ),
    }
