"""Date, expiry indicator, and deadline/reminder extraction."""
import re
from datetime import datetime, timedelta
from typing import List, Dict

from dateutil import parser as date_parser

try:
    import dateparser as _dateparser
except ImportError:
    _dateparser = None

DATE_PATTERN = re.compile(
    r"\b(?:\d{1,2}(?:st|nd|rd|th)?\s+"
    r"(?:January|February|March|April|May|June|July|August|September|October|November|December|"
    r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?,?\s+\d{4}|"
    r"(?:January|February|March|April|May|June|July|August|September|October|November|December|"
    r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}|"
    r"\d{4}-\d{2}-\d{2}|\d{1,2}[/\-]\d{1,2}[/\-]\d{4})\b",
    re.IGNORECASE,
)

EXPIRY_KEYWORDS = [
    "expires", "expiry", "expiration", "expiry date", "termination date",
    "renewal date", "valid until", "end date", "automatically renew",
    "term of this agreement", "deadline",
]


def _parse_iso(raw: str):
    cleaned = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", raw, flags=re.IGNORECASE)
    try:
        return date_parser.parse(cleaned, fuzzy=False).date()
    except (ValueError, OverflowError, TypeError):
        pass
    if _dateparser is not None:
        dt = _dateparser.parse(cleaned)
        if dt:
            return dt.date()
    return None


def find_dates(text: str) -> List[Dict]:
    if not text:
        return []
    found = []
    seen = set()
    for m in DATE_PATTERN.finditer(text):
        raw = m.group(0).strip()
        dt = _parse_iso(raw)
        if not dt:
            continue
        iso = dt.isoformat()
        if iso in seen:
            continue
        seen.add(iso)
        found.append({"date": iso, "text": raw})
    found.sort(key=lambda d: d["date"], reverse=True)
    return found


def detect_expiry_terms(text: str) -> List[str]:
    lower = (text or "").lower()
    return [kw for kw in EXPIRY_KEYWORDS if kw in lower]


def extract_deadlines_and_reminders(
    document_id: str,
    filename: str,
    text: str,
    dates: List[Dict],
) -> List[Dict]:
    reminders = []
    today = datetime.utcnow().date()

    # Look for a notice window in days (e.g., "notice of 90 days", "30-day notice")
    notice_days = 30
    nm = re.search(r"(?:notice\s+of|prior\s+written\s+notice\s+of|minimum)\s+(\d+)\s*days?", text or "", re.IGNORECASE)
    if not nm:
        nm = re.search(r"(\d+)[\-\s]day\s+(?:prior\s+)?(?:written\s+)?notice", text or "", re.IGNORECASE)
    if nm:
        notice_days = int(nm.group(1))

    for idx, d in enumerate(dates[:5]):
        try:
            dt = datetime.strptime(d["date"], "%Y-%m-%d").date()
        except ValueError:
            continue
        days_remaining = (dt - today).days
        if days_remaining < -365:
            continue
        urgency = "Critical" if days_remaining <= 30 else ("Warning" if days_remaining <= 120 else "Normal")
        reminders.append({
            "id": "{}_EXP_{}".format(document_id[:8], idx + 1),
            "filename": filename,
            "date": d["date"],
            "expiry_date": d["date"],
            "days_remaining": days_remaining,
            "type": "Expiry Date" if idx == 0 else "Contract Date",
            "urgency": urgency,
            "notes": "Key date referenced in {}: {} ({}).".format(filename, d["text"], d["date"]),
        })
        if idx == 0 and days_remaining > 0:
            ren_dt = dt - timedelta(days=notice_days)
            ren_days = (ren_dt - today).days
            ren_urg = "Critical" if ren_days <= 30 else ("Warning" if ren_days <= 120 else "Normal")
            reminders.append({
                "id": "{}_REN_1".format(document_id[:8]),
                "filename": filename,
                "date": ren_dt.isoformat(),
                "expiry_date": ren_dt.isoformat(),
                "days_remaining": ren_days,
                "type": "Renewal Deadline",
                "urgency": ren_urg,
                "notes": "Mandatory {}-day advance notice required prior to {}.".format(notice_days, d["date"]),
            })

    return reminders
