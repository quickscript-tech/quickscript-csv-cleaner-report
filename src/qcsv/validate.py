from __future__ import annotations

import re
from datetime import date
from typing import Dict, List, Optional

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def _digits_only_len(phone: str) -> int:
    if not phone:
        return 0
    if phone.startswith("+"):
        phone = phone[1:]
    return sum(ch.isdigit() for ch in phone)


def _is_iso_date(s: str) -> bool:
    # Strict parse to ensure real date
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def validate_row(cleaned: Dict[str, str]) -> List[str]:
    """
    Returns list of reason codes (stable ordering).
    """
    reasons: List[str] = []

    name = (cleaned.get("name") or "").strip()
    email = (cleaned.get("email") or "").strip()
    country = (cleaned.get("country") or "").strip()
    signup_date = (cleaned.get("signup_date") or "").strip()
    phone = (cleaned.get("phone") or "").strip()

    if not name:
        reasons.append("missing_name")

    if not email or not _EMAIL_RE.match(email):
        reasons.append("invalid_email")

    if not signup_date or not _is_iso_date(signup_date):
        reasons.append("invalid_signup_date")

    if not country:
        reasons.append("missing_country")

    if phone:
        if _digits_only_len(phone) < 8:
            reasons.append("phone_too_short")

    return reasons
