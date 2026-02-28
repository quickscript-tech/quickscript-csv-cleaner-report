from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Tuple


def _ts(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _as_rel_posix(path: Path, start: Path) -> str:
    rel = os.path.relpath(path, start=start)
    return rel.replace(os.sep, "/")


@dataclass
class RunLog:
    outdir: Path
    cwd: Path
    input_filename: str
    outdir_display: str
    started_utc: datetime
    invalid_preview: List[Tuple[str, str]]

    def write_end(
        self,
        ended_utc: datetime,
        input_rows: int,
        valid_rows: int,
        invalid_rows: int,
        duplicates_removed: int,
        log_path: Path,
    ) -> None:
        lines: List[str] = []
        lines.append("qcsv run.log")
        lines.append(f"start_utc: {_ts(self.started_utc)}")
        lines.append(f"end_utc: {_ts(ended_utc)}")
        lines.append(f"input_file: {self.input_filename}")
        lines.append(f"outdir: {self.outdir_display}")
        lines.append("")
        lines.append(f"input_rows: {input_rows}")
        lines.append(f"valid_rows: {valid_rows}")
        lines.append(f"invalid_rows: {invalid_rows}")
        lines.append(f"duplicates_removed: {duplicates_removed}")
        lines.append("")
        lines.append("first_5_invalid:")
        if self.invalid_preview:
            for rid, reasons in self.invalid_preview[:5]:
                lines.append(f"  id={rid or '(blank)'} reasons={reasons}")
        else:
            lines.append("  (none)")
        lines.append("")
        lines.append(f"log_path: {_as_rel_posix(log_path, self.cwd)}")
        lines.append("")

        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text("\n".join(lines), encoding="utf-8")
