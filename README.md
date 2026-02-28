# quickscript-csv-cleaner-report

An offline-capable, deterministic (ordering) Python CLI tool that ingests a messy CSV (leads/products-style data), cleans + normalizes fields, validates rows with strict rules, deduplicates by email, and exports:

- `clean.csv` (valid rows only, normalized)
- `errors.csv` (invalid rows + a `reasons` column)
- `report.txt` (human-readable summary)
- `run.log` (audit trail)

> Runs on Debian as a pure CLI tool. No external APIs. Stdlib-only runtime.

---

## Who it’s for

- **Business operations**: cleaning inbound lead lists before importing into CRM
- **Marketing**: dedupe + normalize email/country for segmentation and deliverability
- **Sales**: reduce bad records (missing name, invalid email, unparseable date)
- **Ecommerce**: normalize customer/contact exports before automation workflows

---

## How to run

### 1) Setup (venv + editable install)

```bash
cd quickscript-csv-cleaner-report
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
```
### 2) Run the pipeline

```bash
python -m qcsv --input fixtures/leads_raw.csv --outdir sample_output
```
----

## Output files explained

All outputs are written into --outdir:
- **clean.csv**: only valid rows, cleaned and normalized
- **errors.csv**: only invalid rows, cleaned and normalized, plus:
  - reasons: semicolon-separated reason codes (e.g., invalid_email;missing_country)
- **report.txt** includes:
  - UTC timestamp
  - input rows count
  - valid count
  - invalid count
  - duplicates removed count
  - top 3 invalid reasons (counts)
  - top 5 email domains (counts)
  - output file paths (relative)
- **run.log** includes:
  - start/end UTC timestamps
  - input filename (not absolute path)
  - outdir name (not absolute path)
  - counts
  - first 5 invalid row IDs + reasons (brief)

----

## Why clients care (ROI)

- **Higher CRM integrity**: fewer bounces, fewer broken automations, cleaner reporting
- **Faster list imports**: invalid rows are isolated with explicit reasons
- **Lower manual cleanup time**: deterministic cleaning rules + audit trail
- **Safer operations**: notes are sanitized to remove newline/control characters that can break downstream tools

----

## Limitations

- Email validation uses a **simple regex** (intentional: fast and predictable, not RFC-obsessive).
- Country normalization is Title Case only (does not map aliases like “USA” → “United States”).
- Deduplication is **email-only** and keeps the **first valid occurrence** by input order.
- Reports/logs include timestamps (content ordering is deterministic, timestamps are naturally time-varying).

----

## Suggested screenshots (4) for Upwork/Fiverr

1.	Terminal run: python -m qcsv ... and the generated files listed in sample_output/
2.	clean.csv preview (first 10 rows) showing normalized email/phone/date/country
3.	errors.csv preview highlighting the reasons column
4.	report.txt snippet showing top_invalid_reasons + top_email_domains

## Testing

Stdlib-only end-to-end test:
```bash
python -m unittest -v
```