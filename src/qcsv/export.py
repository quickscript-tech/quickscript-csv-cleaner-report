from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Sequence

from .io import SCHEMA_FIELDS, write_csv_rows

ERROR_FIELDS: Sequence[str] = tuple(SCHEMA_FIELDS) + ("reasons",)


def write_clean_csv(outdir: Path, rows: Iterable[Dict[str, str]]) -> Path:
    path = outdir / "clean.csv"
    write_csv_rows(path, SCHEMA_FIELDS, rows)
    return path


def write_errors_csv(outdir: Path, error_rows: List[Dict[str, str]]) -> Path:
    path = outdir / "errors.csv"
    write_csv_rows(path, ERROR_FIELDS, error_rows)
    return path
