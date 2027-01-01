"""Shared limits for user-entered text. Keep legitimate punctuation and line breaks."""

import re
from ncr.exceptions import ReportError

HIDDEN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b\u202a-\u202e\u2066-\u2069\ufeff\ud800-\udfff]")
LIMITS = {
    "description": 1200, "action": 1200, "problem_statement": 1200, "closing_note": 1200,
    "serial_no": 160, "evidence_ref": 160, "cause_chain": 1200, "lot_id": 36,
    "actor_id": 64, "owner": 64, "approver_id": 64, "detected_by": 64,
}

def clean_text(field, text):
    if not isinstance(text, str):
        return text
    limit = LIMITS.get(field, 160)
    if HIDDEN.search(text) or len(text.strip()) > limit:
        raise ReportError(f"{field} must have at most {limit} characters and no hidden controls.", "INVALID_TEXT")
    return text.strip()

def clean_input(data):
    if not isinstance(data, dict):
        return data
    result = {}
    for field, value in data.items():
        if field == "cause_chain" and isinstance(value, list):
            result[field] = [clean_text(field, cause) for cause in value]
        else:
            result[field] = clean_text(field, value)
    return result
