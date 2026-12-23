"""Min-heap Priority Queue for document deadlines and reminders."""
import heapq
from datetime import datetime
from typing import List, Dict


class DeadlinePriorityQueue:
    def __init__(self):
        self._heap = []
        self._entries = {}  # type: Dict[str, Dict]
        self._counter = 0

    def _compute_days_and_urgency(self, expiry_date: str):
        try:
            dt = datetime.strptime(expiry_date, "%Y-%m-%d").date()
            days = (dt - datetime.utcnow().date()).days
        except (ValueError, TypeError):
            return None, "Normal"
        urgency = "Critical" if days <= 30 else ("Warning" if days <= 120 else "Normal")
        return days, urgency

    def add_document(
        self,
        document_id: str,
        filename: str,
        expiry_date: str,
        priority: int = 2,
        risk_level: str = "Medium",
        notes: str = "",
    ):
        days_remaining, urgency = self._compute_days_and_urgency(expiry_date)
        record = {
            "document_id": document_id,
            "filename": filename,
            "expiry_date": expiry_date,
            "date": expiry_date,
            "days_remaining": days_remaining,
            "priority": priority,
            "urgency": urgency,
            "risk_level": risk_level,
            "notes": notes,
        }
        self._entries[document_id] = record
        self._counter += 1
        sort_days = days_remaining if days_remaining is not None else 99999
        heapq.heappush(self._heap, (priority, sort_days, self._counter, document_id))

    def remove_document(self, document_id: str):
        self._entries.pop(document_id, None)

    def get_all(self) -> List[Dict]:
        result = []
        seen = set()
        for _, _, _, doc_id in sorted(self._heap):
            if doc_id in self._entries and doc_id not in seen:
                seen.add(doc_id)
                result.append(self._entries[doc_id])
        return result


global_priority_queue = DeadlinePriorityQueue()
