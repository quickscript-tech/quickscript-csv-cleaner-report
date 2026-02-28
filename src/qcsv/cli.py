from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from .clean import clean_row
from .dedupe import dedupe_by_email
from .export import write_clean_csv, write_errors_csv
from .io import SCHEMA_FIELDS, read_csv_rows
from .log import RunLog
from .report import ReportInputs, build_report_text
from .validate import validate_row


@dataclass(frozen=True)
class PipelineResult:
    input_rows: int
    valid_rows: int
    invalid_rows: int
    duplicates_removed: int


def run_pipeline(input_path: Path, outdir: Path, cwd: Path) -> PipelineResult:
    started = datetime.now(timezone.utc)

    input_data = read_csv_rows(input_path)

    invalid_rows_out: List[Dict[str, str]] = []
    valid_rows_pre_dedupe: List[Dict[str, str]] = []

    invalid_reasons_counter: Counter = Counter()
    invalid_preview: List[Tuple[str, str]] = []

    for row in input_data.rows:
        cleaned = clean_row(row)
        reasons = validate_row(cleaned)
        if reasons:
            reasons_str = ";".join(reasons)  # stable join order
            out = dict(cleaned)
            out["reasons"] = reasons_str
            invalid_rows_out.append(out)

            for r in reasons:
                invalid_reasons_counter[r] += 1

            if len(invalid_preview) < 5:
                invalid_preview.append((cleaned.get("id", ""), reasons_str))
        else:
            valid_rows_pre_dedupe.append(cleaned)

    deduped = dedupe_by_email(valid_rows_pre_dedupe)
    valid_rows_final = deduped.kept
    duplicates_removed = deduped.duplicates_removed

    outdir.mkdir(parents=True, exist_ok=True)
    clean_path = write_clean_csv(outdir, valid_rows_final)
    errors_path = write_errors_csv(outdir, invalid_rows_out)

    # Email domain stats from final valid set (the actual clean.csv)
    domains_counter: Counter = Counter()
    for r in valid_rows_final:
        email = (r.get("email") or "").strip().lower()
        if "@" in email:
            domains_counter[email.split("@", 1)[1]] += 1

    report_path = outdir / "report.txt"
    log_path = outdir / "run.log"

    report_text = build_report_text(
        ReportInputs(
            started_utc=started,
            input_rows=input_data.input_rows_count,
            valid_rows=len(valid_rows_final),
            invalid_rows=len(invalid_rows_out),
            duplicates_removed=duplicates_removed,
            invalid_reasons_counter=invalid_reasons_counter,
            email_domains_counter=domains_counter,
            output_clean=clean_path,
            output_errors=errors_path,
            output_report=report_path,
            output_log=log_path,
            cwd=cwd,
        )
    )
    report_path.write_text(report_text, encoding="utf-8")

    # run.log (audit trail)
    outdir_display = str(outdir) if not outdir.is_absolute() else outdir.name
    runlog = RunLog(
        outdir=outdir,
        cwd=cwd,
        input_filename=input_path.name,
        outdir_display=outdir_display,
        started_utc=started,
        invalid_preview=invalid_preview,
    )
    ended = datetime.now(timezone.utc)
    runlog.write_end(
        ended_utc=ended,
        input_rows=input_data.input_rows_count,
        valid_rows=len(valid_rows_final),
        invalid_rows=len(invalid_rows_out),
        duplicates_removed=duplicates_removed,
        log_path=log_path,
    )

    return PipelineResult(
        input_rows=input_data.input_rows_count,
        valid_rows=len(valid_rows_final),
        invalid_rows=len(invalid_rows_out),
        duplicates_removed=duplicates_removed,
    )


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="qcsv",
        description="Offline CSV cleaner + validator + deduper that exports clean/errors/report/log outputs.",
    )
    p.add_argument("--input", required=True, help="Path to input CSV (messy).")
    p.add_argument("--outdir", required=True, help="Output directory (will be created).")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(list(argv) if argv is not None else None)

    cwd = Path.cwd()
    input_path = Path(args.input)
    outdir = Path(args.outdir)

    # Resolve for reading/writing correctness, but do NOT print absolute paths into outputs.
    input_path_resolved = input_path.resolve()
    outdir_resolved = outdir.resolve()

    if not input_path_resolved.exists():
        raise SystemExit(f"Input not found: {args.input}")

    run_pipeline(input_path_resolved, outdir_resolved, cwd=cwd)
    return 0
