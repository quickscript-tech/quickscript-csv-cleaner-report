from __future__ import annotations

import re
from datetime import datetime
from typing import Dict, Optional

_DATE_FORMATS = (
    "%Y-%m-%d",      # 2025-01-13
    "%d/%m/%Y",      # 13/01/2025
    "%m/%d/%Y",      # 01/13/2025
    "%Y/%m/%d",      # 2025/01/15
    "%d-%m-%Y",      # 15-01-2025
    "%b %d, %Y",     # Feb 01, 2025
    "%B %d, %Y",     # March 1, 2025
)

_SIMPLE_WHITESPACE_RE = re.compile(r"\s+")


def _trim(s: str) -> str:
    return s.strip()


def clean_email(email: str) -> str:
    return _trim(email).lower()


def clean_text(s: str) -> str:
    # Trim and collapse internal whitespace deterministically
    s = _trim(s)
    s = _SIMPLE_WHITESPACE_RE.sub(" ", s)
    return s


def clean_country(country: str) -> str:
    country = clean_text(country)
    # Title-case (keeps it simple; does not attempt special cases like "USA")
    return country.title()


def clean_phone(phone: str) -> str:
    raw = clean_text(phone)
    if not raw:
        return ""

    keep_plus = raw.startswith("+")
    digits = re.sub(r"\D+", "", raw)
    if not digits:
        return ""

    return f"+{digits}" if keep_plus else digits


def sanitize_notes(notes: str) -> str:
    # 1) trim
    s = _trim(notes)

    # 2) Replace common line breaks / tabs with spaces
    s = s.replace("\r\n", " ").replace("\n", " ").replace("\r", " ").replace("\t", " ")

    # 3) Drop non-printable characters deterministically (keep normal unicode printables)
    s = "".join(ch if ch.isprintable() else " " for ch in s)

    # 4) Collapse whitespace
    s = _SIMPLE_WHITESPACE_RE.sub(" ", s).strip()
    return s


def parse_date_to_iso(raw_date: str) -> Optional[str]:
    s = clean_text(raw_date)
    if not s:
        return None

    for fmt in _DATE_FORMATS:
        try:
            dt = datetime.strptime(s, fmt)
            return dt.date().isoformat()
        except ValueError:
            continue
    return None


def clean_row(row: Dict[str, str]) -> Dict[str, str]:
    """
    Returns a NEW dict with normalized fields (does not validate).
    """
    out = dict(row)

    out["id"] = clean_text(out.get("id", ""))
    out["name"] = clean_text(out.get("name", ""))
    out["email"] = clean_email(out.get("email", ""))
    out["phone"] = clean_phone(out.get("phone", ""))
    out["company"] = clean_text(out.get("company", ""))
    out["country"] = clean_country(out.get("country", ""))
    out["source"] = clean_text(out.get("source", ""))
    out["notes"] = sanitize_notes(out.get("notes", ""))

    iso = parse_date_to_iso(out.get("signup_date", ""))
    out["signup_date"] = iso or clean_text(out.get("signup_date", ""))

    return out