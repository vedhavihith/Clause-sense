"""Splits cleaned document text into structured clauses."""
import re
from typing import List, Dict

HEADING_PATTERN = re.compile(
    r"^(?:(?:ARTICLE|SECTION|CLAUSE)\s+[IVXLC0-9]+[\.:\-\s]*|"
    r"\d+(?:\.\d+)*[\.\)]\s+)"
    r"([A-Z][A-Za-z0-9 ,&/\-()]{2,80})",
    re.MULTILINE,
)

PAGE_MARKER_PATTERN = re.compile(r"\[PAGE\s+(\d+)\]", re.IGNORECASE)


def _page_at_offset(text: str, offset: int) -> int:
    current = 1
    for m in PAGE_MARKER_PATTERN.finditer(text):
        if m.start() <= offset:
            current = int(m.group(1))
        else:
            break
    return current


def split_into_clauses(text: str) -> List[Dict]:
    if not text or not text.strip():
        return []

    matches = list(HEADING_PATTERN.finditer(text))
    clauses = []

    if len(matches) >= 2:
        for idx, m in enumerate(matches):
            start = m.start()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
            body = PAGE_MARKER_PATTERN.sub("", text[start:end]).strip()
            if len(body) < 15:
                continue
            first_line = body.split("\n", 1)[0].strip()
            heading = first_line[:90]
            if "." in heading and len(heading) > 65:
                heading = heading.split(".", 1)[0].strip()
            clauses.append({
                "clause_id": "C{:03d}".format(len(clauses) + 1),
                "heading": heading,
                "text": body,
                "page": _page_at_offset(text, start),
            })
    else:
        parts = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]
        offset = 0
        for part in parts:
            pos = text.find(part, offset)
            if pos >= 0:
                offset = pos + len(part)
            body = PAGE_MARKER_PATTERN.sub("", part).strip()
            if len(body) < 20:
                continue
            first_line = body.split("\n", 1)[0].strip()
            heading = first_line[:60] + ("..." if len(first_line) > 60 else "")
            clauses.append({
                "clause_id": "C{:03d}".format(len(clauses) + 1),
                "heading": heading,
                "text": body,
                "page": _page_at_offset(text, max(pos, 0)),
            })

    if not clauses:
        body = PAGE_MARKER_PATTERN.sub("", text).strip()
        if body:
            clauses.append({
                "clause_id": "C001",
                "heading": "Document Body",
                "text": body,
                "page": 1,
            })

    return clauses
