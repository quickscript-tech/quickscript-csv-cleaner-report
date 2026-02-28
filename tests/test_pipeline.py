import csv
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from qcsv.cli import run_pipeline


class TestPipelineEndToEnd(unittest.TestCase):
    def test_pipeline_outputs_and_report_sections(self):
        repo_root = Path(__file__).resolve().parents[1]
        fixture = repo_root / "fixtures" / "leads_raw.csv"
        self.assertTrue(fixture.exists(), "Fixture CSV must exist")

        with TemporaryDirectory() as td:
            outdir = Path(td) / "out"
            result = run_pipeline(fixture, outdir, cwd=repo_root)

            clean_path = outdir / "clean.csv"
            errors_path = outdir / "errors.csv"
            report_path = outdir / "report.txt"
            log_path = outdir / "run.log"

            for p in (clean_path, errors_path, report_path, log_path):
                self.assertTrue(p.exists(), f"Missing output file: {p.name}")

            # input rows
            with fixture.open(newline="", encoding="utf-8") as f:
                input_rows = sum(1 for _ in csv.DictReader(f))

            # output rows
            with clean_path.open(newline="", encoding="utf-8") as f:
                clean_rows = sum(1 for _ in csv.DictReader(f))
            with errors_path.open(newline="", encoding="utf-8") as f:
                err_rows = sum(1 for _ in csv.DictReader(f))

            self.assertLessEqual(clean_rows + err_rows, input_rows)
            self.assertGreaterEqual(result.duplicates_removed, 1)

            report = report_path.read_text(encoding="utf-8")
            self.assertIn("top_invalid_reasons:", report)
            self.assertRegex(report, r"duplicates_removed:\s+\d+")


if __name__ == "__main__":
    unittest.main()
