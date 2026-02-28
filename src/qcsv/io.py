from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

SCHEMA_FIELDS: Sequence[str] = (
    "id",
    "name",
    "email",
    "phone",
    "company",
    "country",
    "signup_date",
    "source",
    "notes",
)


@dataclass(frozen=True)
class InputData:
    rows: List[Dict[str, str]]
    input_rows_count: int


def read_csv_rows(input_path: Path) -> InputData:
    """
    Read CSV into a list[dict]. Missing fields are filled with empty strings.
    Preserves input order deterministically.
    """
    with input_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("Input CSV has no header row.")

        # Strict: must include at least the schema columns
        missing = [c for c in SCHEMA_FIELDS if c not in reader.fieldnames]
        if missing:
            raise ValueError(f"Input CSV missing required columns: {', '.join(missing)}")

        out: List[Dict[str, str]] = []
        for row in reader:
            normalized: Dict[str, str] = {k: (row.get(k) or "") for k in SCHEMA_FIELDS}
            out.append(normalized)

    return InputData(rows=out, input_rows_count=len(out))


def write_csv_rows(path: Path, fieldnames: Sequence[str], rows: Iterable[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(fieldnames), extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: (r.get(k) or "") for k in fieldnames})
