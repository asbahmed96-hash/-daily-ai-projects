#!/usr/bin/env python3
"""Attendance tracker: turn a simple CSV log into a clear summary.

Input CSV columns: date,student,status
  date    : YYYY-MM-DD
  student : any name / id
  status  : present | absent | late | excused
            (Arabic also works: حاضر | غائب | متأخر | بعذر)

Attendance % counts present + late as attended, and excused days are
excluded from the denominator (they neither help nor hurt).

No third-party libraries. Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

STATUS_ALIASES = {
    "present": "present", "p": "present", "حاضر": "present",
    "absent": "absent", "a": "absent", "غائب": "absent", "غايب": "absent",
    "late": "late", "l": "late", "متأخر": "late", "متاخر": "late",
    "excused": "excused", "e": "excused", "بعذر": "excused", "عذر": "excused",
}


def load_rows(path: Path) -> tuple[list[dict], list[str]]:
    """Read the CSV, returning (valid rows, human-readable problems)."""
    rows, problems = [], []
    seen: set[tuple[str, str]] = set()
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            return [], ["الملف فاضي / empty file"]
        fields = {f.strip().lower(): f for f in reader.fieldnames if f}
        missing = [c for c in ("date", "student", "status") if c not in fields]
        if missing:
            return [], [f"أعمدة ناقصة / missing columns: {', '.join(missing)}"]
        for lineno, raw in enumerate(reader, start=2):
            day = (raw[fields["date"]] or "").strip()
            student = (raw[fields["student"]] or "").strip()
            status_raw = (raw[fields["status"]] or "").strip().lower()
            if not (day or student or status_raw):
                continue  # blank line
            try:
                date.fromisoformat(day)
            except ValueError:
                problems.append(f"سطر {lineno}: تاريخ غير صالح '{day}'")
                continue
            if not student:
                problems.append(f"سطر {lineno}: اسم الطالب فاضي")
                continue
            status = STATUS_ALIASES.get(status_raw)
            if status is None:
                problems.append(f"سطر {lineno}: حالة غير معروفة '{status_raw}'")
                continue
            key = (day, student)
            if key in seen:
                problems.append(f"سطر {lineno}: مكرر — {student} في {day} (اتجاهل)")
                continue
            seen.add(key)
            rows.append({"date": day, "student": student, "status": status})
    return rows, problems


def summarize(rows: list[dict], warn_below: float) -> list[dict]:
    per: dict[str, dict] = defaultdict(
        lambda: {"present": 0, "absent": 0, "late": 0, "excused": 0,
                 "absent_dates": []})
    for r in rows:
        s = per[r["student"]]
        s[r["status"]] += 1
        if r["status"] == "absent":
            s["absent_dates"].append(r["date"])
    summary = []
    for student, s in per.items():
        counted = s["present"] + s["late"] + s["absent"]
        pct = round(100 * (s["present"] + s["late"]) / counted, 1) if counted else 100.0
        summary.append({
            "student": student, **s,
            "total_days": counted + s["excused"],
            "attendance_pct": pct,
            "warning": pct < warn_below,
        })
    summary.sort(key=lambda x: (x["attendance_pct"], x["student"]))
    return summary


def to_markdown(summary: list[dict], warn_below: float) -> str:
    lines = [
        "# تقرير الحضور والغياب / Attendance report",
        "",
        f"حد التحذير: أقل من {warn_below:g}% حضور ⚠️",
        "",
        "| الطالب | حاضر | متأخر | غائب | بعذر | نسبة الحضور |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for s in summary:
        mark = " ⚠️" if s["warning"] else ""
        lines.append(
            f"| {s['student']} | {s['present']} | {s['late']} | {s['absent']} "
            f"| {s['excused']} | {s['attendance_pct']:g}%{mark} |")
    warned = [s for s in summary if s["warning"]]
    if warned:
        lines += ["", "## محتاجين متابعة / Needs follow-up", ""]
        for s in warned:
            dates = "، ".join(sorted(s["absent_dates"])) or "—"
            lines.append(
                f"- **{s['student']}**: حضور {s['attendance_pct']:g}% — "
                f"أيام الغياب: {dates}")
    return "\n".join(lines) + "\n"


def write_csv(summary: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["student", "present", "late", "absent", "excused",
                    "total_days", "attendance_pct", "warning"])
        for s in summary:
            w.writerow([s["student"], s["present"], s["late"], s["absent"],
                        s["excused"], s["total_days"], s["attendance_pct"],
                        "yes" if s["warning"] else "no"])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Attendance tracker / متتبّع الحضور والغياب")
    ap.add_argument("csv_file", help="CSV with date,student,status columns")
    ap.add_argument("--warn-below", type=float, default=75.0,
                    help="warn when attendance %% is below this (default 75)")
    ap.add_argument("--out-dir", default=".",
                    help="folder for attendance-report.md / .csv / .json")
    args = ap.parse_args(argv)

    src = Path(args.csv_file)
    if not src.is_file():
        print(f"الملف مش موجود: {src}", file=sys.stderr)
        return 2
    if not 0 <= args.warn_below <= 100:
        print("--warn-below لازم يكون بين 0 و 100", file=sys.stderr)
        return 2

    rows, problems = load_rows(src)
    for p in problems:
        print(f"⚠️ {p}", file=sys.stderr)
    if not rows:
        print("مفيش صفوف صالحة في الملف.", file=sys.stderr)
        return 1

    summary = summarize(rows, args.warn_below)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "attendance-report.md").write_text(
        to_markdown(summary, args.warn_below), encoding="utf-8")
    write_csv(summary, out / "attendance-summary.csv")
    (out / "attendance-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    warned = sum(1 for s in summary if s["warning"])
    print(f"✅ {len(summary)} طالب، {len(rows)} سجل — "
          f"{warned} تحت حد التحذير ({args.warn_below:g}%).")
    print(f"التقارير في: {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
