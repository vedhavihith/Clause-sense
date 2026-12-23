"""JSON-persisted reviewer feedback storage."""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict

FEEDBACK_FILE = Path(__file__).resolve().parent.parent / "data" / "feedback.json"


def _load_all() -> Dict[str, Dict[str, Dict]]:
    if not FEEDBACK_FILE.exists():
        return {}
    try:
        return json.loads(FEEDBACK_FILE.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {}


def _save_all(data: Dict[str, Dict[str, Dict]]):
    FEEDBACK_FILE.parent.mkdir(parents=True, exist_ok=True)
    FEEDBACK_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def save_reviewer_feedback(
    document_id: str,
    finding_id: str,
    finding_type: str = "clause_risk",
    feedback_type: str = "correct",
    comment: str = "",
    reviewer: str = "Legal Reviewer",
) -> Dict:
    data = _load_all()
    if document_id not in data:
        data[document_id] = {}
    record = {
        "document_id": document_id,
        "finding_id": finding_id,
        "finding_type": finding_type,
        "feedback_type": feedback_type,
        "comment": comment,
        "reviewer": reviewer,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    data[document_id][finding_id] = record
    _save_all(data)
    return record


def get_feedback_for_document(document_id: str) -> Dict[str, Dict]:
    return _load_all().get(document_id, {})


def get_feedback_statistics() -> Dict:
    data = _load_all()
    counts = {"correct": 0, "incorrect": 0, "needs_review": 0}
    total = 0
    for doc_map in data.values():
        for rec in doc_map.values():
            total += 1
            ft = rec.get("feedback_type", "needs_review")
            counts[ft] = counts.get(ft, 0) + 1
    return {
        "total_documents_reviewed": len(data),
        "total_feedback_entries": total,
        "breakdown": counts,
    }
