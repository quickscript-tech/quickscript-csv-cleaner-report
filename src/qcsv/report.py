from __future__ import annotations

import os
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


def _as_rel_posix(path: Path, start: Path) -> str:
    rel = os.path.relpath(path, start=start)
    return rel.replace(os.sep, "/")


def _top_n(counter: Counter, n: int) -> List[Tuple[str, int]]:
    # Deterministic: sort by count desc, then key asc
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


@dataclass(frozen=True)
class ReportInputs:
    started_utc: datetime
    input_rows: int
    valid_rows: int
    invalid_rows: int
    duplicates_removed: int
    invalid_reasons_counter: Counter
    email_domains_counter: Counter
    output_clean: Path
    output_errors: Path
    output_report: Path
    output_log: Path
    cwd: Path


def build_report_text(ri: ReportInputs) -> str:
    ts = ri.started_utc.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

    top_invalid = _top_n(ri.invalid_reasons_counter, 3)
    top_domains = _top_n(ri.email_domains_counter, 5)

    lines: List[str] = []
    lines.append("quickscript-csv-cleaner-report")
    lines.append(f"timestamp_utc: {ts}")
    lines.append("")
    lines.append(f"input_rows: {ri.input_rows}")
    lines.append(f"valid_rows: {ri.valid_rows}")
    lines.append(f"invalid_rows: {ri.invalid_rows}")
    lines.append(f"duplicates_removed: {ri.duplicates_removed}")
    lines.append("")
    lines.append("top_invalid_reasons:")
    if top_invalid:
        for k, v in top_invalid:
            lines.append(f"  {k}: {v}")
    else:
        lines.append("  (none)")
    lines.append("")
    lines.append("top_email_domains:")
    if top_domains:
        for k, v in top_domains:
            lines.append(f"  {k}: {v}")
    else:
        lines.append("  (none)")
    lines.append("")
    lines.append("outputs:")
    lines.append(f"  clean_csv: {_as_rel_posix(ri.output_clean, ri.cwd)}")
    lines.append(f"  errors_csv: {_as_rel_posix(ri.output_errors, ri.cwd)}")
    lines.append(f"  report_txt: {_as_rel_posix(ri.output_report, ri.cwd)}")
    lines.append(f"  run_log: {_as_rel_posix(ri.output_log, ri.cwd)}")
    lines.append("")

    return "\n".join(lines)
