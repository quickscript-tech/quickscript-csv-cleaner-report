from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set


@dataclass(frozen=True)
class DedupeResult:
    kept: List[Dict[str, str]]
    duplicates_removed: int


def dedupe_by_email(valid_rows: List[Dict[str, str]]) -> DedupeResult:
    """
    Keep the first occurrence of each email (input order), drop subsequent.
    """
    seen: Set[str] = set()
    kept: List[Dict[str, str]] = []
    dup = 0

    for r in valid_rows:
        email = (r.get("email") or "").strip().lower()
        if email and email in seen:
            dup += 1
            continue
        if email:
            seen.add(email)
        kept.append(r)

    return DedupeResult(kept=kept, duplicates_removed=dup)
