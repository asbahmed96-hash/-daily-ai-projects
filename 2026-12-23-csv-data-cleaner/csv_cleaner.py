#!/usr/bin/env python3
"""CSV Data Cleaner — منظّف بيانات CSV.

Cleans a messy CSV file: trims stray spaces, drops empty rows, removes
duplicate rows, optionally converts Arabic-Indic digits (٠١٢٣) to Western
digits (0123), drops fully-empty columns, fixes blank/duplicate headers,
and writes a JSON report describing exactly what changed.

Standard library only. No API keys, no network.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

# Arabic-Indic (٠-٩) and Eastern Arabic-Indic (۰-۹) -> 0-9
_DIGIT_TABLE = {}
for _i in range(10):
    _DIGIT_TABLE[ord("٠") + _i] = str(_i)
    _DIGIT_TABLE[ord("۰") + _i] = str(_i)


def normalize_digits(text: str) -> str:
    """Convert Arabic-Indic digits in *text* to Western digits."""
    return text.translate(_DIGIT_TABLE)


def clean_cell(value: str, *, digits: bool = False) -> str:
    cleaned = " ".join((value or "").split())
    if digits:
        cleaned = normalize_digits(cleaned)
    return cleaned


def fix_headers(headers: list[str]) -> list[str]:
    """Strip headers, name blanks column_N, suffix duplicates _2, _3..."""
    seen: dict[str, int] = {}
    fixed: list[str] = []
    for index, raw in enumerate(headers, start=1):
        name = clean_cell(raw) or f"column_{index}"
        count = seen.get(name, 0) + 1
        seen[name] = count
        fixed.append(name if count == 1 else f"{name}_{count}")
    return fixed


def detect_delimiter(sample: str) -> str:
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        return ","


def clean_rows(
    headers: list[str],
    rows: list[list[str]],
    *,
    dedupe: bool = True,
    digits: bool = False,
    drop_empty_columns: bool = False,
) -> tuple[list[str], list[list[str]], dict]:
    report = {
        "rows_in": len(rows),
        "empty_rows_removed": 0,
        "duplicate_rows_removed": 0,
        "cells_trimmed": 0,
        "cells_digits_normalized": 0,
        "columns_dropped": [],
    }
    width = max([len(headers)] + [len(r) for r in rows])
    headers = fix_headers(headers + [""] * (width - len(headers)))

    cleaned: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for row in rows:
        padded = row + [""] * (width - len(row))
        out_row = []
        for cell in padded:
            value = clean_cell(cell, digits=digits)
            if value != cell:
                report["cells_trimmed"] += 1
            if digits and normalize_digits(cell) != cell:
                report["cells_digits_normalized"] += 1
            out_row.append(value)
        if not any(out_row):
            report["empty_rows_removed"] += 1
            continue
        key = tuple(out_row)
        if dedupe and key in seen:
            report["duplicate_rows_removed"] += 1
            continue
        seen.add(key)
        cleaned.append(out_row)

    if drop_empty_columns and cleaned:
        keep = [i for i in range(width) if any(r[i] for r in cleaned)]
        report["columns_dropped"] = [headers[i] for i in range(width) if i not in keep]
        headers = [headers[i] for i in keep]
        cleaned = [[r[i] for i in keep] for r in cleaned]

    report["rows_out"] = len(cleaned)
    report["missing_per_column"] = {
        headers[i]: sum(1 for r in cleaned if not r[i]) for i in range(len(headers))
    }
    return headers, cleaned, report


def clean_csv_text(text: str, **options) -> tuple[str, dict]:
    delimiter = detect_delimiter(text[:4096])
    parsed = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    if not parsed:
        raise ValueError("الملف فاضي / the file is empty")
    headers, rows, report = clean_rows(parsed[0], parsed[1:], **options)
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(rows)
    report["delimiter_detected"] = delimiter
    return buffer.getvalue(), report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="نضّف ملف CSV ملخبط / Clean a messy CSV file"
    )
    parser.add_argument("input", help="input CSV file")
    parser.add_argument("-o", "--output", help="output CSV (default: <name>_clean.csv)")
    parser.add_argument("--report", help="write a JSON report to this path")
    parser.add_argument("--keep-duplicates", action="store_true",
                        help="do not remove duplicate rows")
    parser.add_argument("--normalize-digits", action="store_true",
                        help="convert Arabic-Indic digits ٠١٢٣ to 0123")
    parser.add_argument("--drop-empty-columns", action="store_true",
                        help="drop columns that are empty in every row")
    args = parser.parse_args(argv)

    source = Path(args.input)
    if not source.is_file():
        print(f"مش لاقي الملف: {source}", file=sys.stderr)
        return 1
    # utf-8-sig so Excel-exported Arabic CSVs open correctly.
    text = source.read_text(encoding="utf-8-sig")
    try:
        cleaned, report = clean_csv_text(
            text,
            dedupe=not args.keep_duplicates,
            digits=args.normalize_digits,
            drop_empty_columns=args.drop_empty_columns,
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    output = Path(args.output) if args.output else source.with_name(
        f"{source.stem}_clean.csv"
    )
    # utf-8-sig so Excel shows Arabic correctly when reopening the result.
    output.write_text(cleaned, encoding="utf-8-sig")
    if args.report:
        Path(args.report).write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print(
        f"تمام ✅ {report['rows_in']} صف دخلوا، {report['rows_out']} صف طلعوا "
        f"(اتشال {report['empty_rows_removed']} فاضي و"
        f"{report['duplicate_rows_removed']} مكرر) → {output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
