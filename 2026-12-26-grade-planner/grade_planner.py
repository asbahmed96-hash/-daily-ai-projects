#!/usr/bin/env python3
"""Grade Planner — GPA calculator + "what do I need?" target planner.

Reads subjects from CSV or JSON, computes the weighted GPA on a 4.0 scale
(and the weighted percentage), and answers the question every student asks:
"what average do I need in my remaining subjects to reach my target GPA?"

No third-party libraries. Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

# Letter grade -> grade points (4.0 scale) and a representative percentage.
LETTER_POINTS: dict[str, Decimal] = {
    "A+": Decimal("4.0"), "A": Decimal("4.0"), "A-": Decimal("3.7"),
    "B+": Decimal("3.3"), "B": Decimal("3.0"), "B-": Decimal("2.7"),
    "C+": Decimal("2.3"), "C": Decimal("2.0"), "C-": Decimal("1.7"),
    "D+": Decimal("1.3"), "D": Decimal("1.0"), "D-": Decimal("0.7"),
    "F": Decimal("0.0"),
}

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def normalize_number(text: str) -> Decimal:
    """Parse a number written with Arabic-Indic digits or a comma decimal."""
    cleaned = str(text).strip().translate(ARABIC_DIGITS).replace(",", ".").rstrip("%")
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        raise ValueError(f"not a number: {text!r}") from None


def percent_to_points(percent: Decimal) -> Decimal:
    """Convert a percentage (0-100) to grade points on the 4.0 scale."""
    if percent < 0 or percent > 100:
        raise ValueError(f"percentage out of range 0-100: {percent}")
    for floor, points in [
        (90, "4.0"), (85, "3.7"), (80, "3.3"), (75, "3.0"), (70, "2.7"),
        (65, "2.3"), (60, "2.0"), (55, "1.7"), (50, "1.3"), (45, "1.0"),
    ]:
        if percent >= floor:
            return Decimal(points)
    return Decimal("0.0")


def points_to_letter(points: Decimal) -> str:
    for letter in ("A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-"):
        if points >= LETTER_POINTS[letter] - Decimal("0.15"):
            return letter
    return "F"


@dataclass
class Subject:
    name: str
    credits: Decimal
    points: Decimal | None = None      # None = not taken yet (remaining)
    percent: Decimal | None = None

    @property
    def done(self) -> bool:
        return self.points is not None


def parse_grade(raw: str) -> tuple[Decimal, Decimal | None]:
    """Return (points, percent-or-None) for a letter, percentage, or points value.

    'A' -> letter; '87' / '87%' -> percentage; '3.7' -> grade points directly.
    A bare number <= 4.0 is treated as grade points, above that as a percentage.
    """
    text = str(raw).strip().translate(ARABIC_DIGITS)
    if text.upper() in LETTER_POINTS:
        return LETTER_POINTS[text.upper()], None
    value = normalize_number(text)
    if text.endswith("%") or value > 4:
        return percent_to_points(value), value
    if value < 0:
        raise ValueError(f"grade points out of range 0-4: {raw!r}")
    return value, None


def load_subjects(path: Path) -> list[Subject]:
    text = path.read_text(encoding="utf-8-sig")
    rows: list[dict] = []
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        rows = data["subjects"] if isinstance(data, dict) else data
    else:  # CSV / TSV
        delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
        rows = list(csv.DictReader(text.splitlines(), delimiter=delimiter))

    subjects: list[Subject] = []
    for i, row in enumerate(rows, start=1):
        row = {str(k).strip().lower(): v for k, v in row.items() if k}
        name = str(row.get("name") or row.get("subject") or f"Subject {i}").strip()
        credits_raw = row.get("credits") or row.get("hours") or row.get("credit_hours")
        if credits_raw in (None, ""):
            raise ValueError(f"row {i} ({name}): missing credits")
        credits = normalize_number(str(credits_raw))
        if credits <= 0:
            raise ValueError(f"row {i} ({name}): credits must be positive")
        grade_raw = row.get("grade")
        if grade_raw in (None, "", "-"):
            subjects.append(Subject(name, credits))
        else:
            points, percent = parse_grade(str(grade_raw))
            subjects.append(Subject(name, credits, points, percent))
    if not subjects:
        raise ValueError("no subjects found in the input file")
    return subjects


def summarize(subjects: list[Subject]) -> dict:
    done = [s for s in subjects if s.done]
    remaining = [s for s in subjects if not s.done]
    done_credits = sum((s.credits for s in done), Decimal(0))
    remaining_credits = sum((s.credits for s in remaining), Decimal(0))
    quality = sum((s.credits * s.points for s in done), Decimal(0))
    gpa = quality / done_credits if done_credits else None
    pct_rows = [s for s in done if s.percent is not None]
    pct_credits = sum((s.credits for s in pct_rows), Decimal(0))
    weighted_percent = (
        sum((s.credits * s.percent for s in pct_rows), Decimal(0)) / pct_credits
        if pct_credits else None
    )
    return {
        "done_subjects": len(done),
        "remaining_subjects": len(remaining),
        "done_credits": done_credits,
        "remaining_credits": remaining_credits,
        "total_credits": done_credits + remaining_credits,
        "quality_points": quality,
        "gpa": gpa,
        "weighted_percent": weighted_percent,
    }


def needed_average(summary: dict, target: Decimal) -> dict:
    """Average grade points needed across remaining credits to hit `target`."""
    if target < 0 or target > 4:
        raise ValueError("target GPA must be between 0 and 4.0")
    total = summary["total_credits"]
    remaining = summary["remaining_credits"]
    if remaining == 0:
        reached = summary["gpa"] is not None and summary["gpa"] >= target
        return {"status": "already_reached" if reached else "no_remaining",
                "needed": None}
    needed = (target * total - summary["quality_points"]) / remaining
    if needed <= 0:
        status = "already_guaranteed"
    elif needed > 4:
        status = "impossible"
    else:
        status = "achievable"
    return {"status": status, "needed": needed}


def fmt(value: Decimal | None, places: int = 2) -> str:
    return "-" if value is None else f"{value:.{places}f}"


def render(subjects: list[Subject], summary: dict, target: Decimal | None) -> str:
    lines = ["| المادة / Subject | الساعات / Credits | الدرجة / Grade | النقاط / Points |",
             "|---|---|---|---|"]
    for s in subjects:
        grade = fmt(s.percent, 0) + "%" if s.percent is not None else (
            points_to_letter(s.points) if s.done else "لسه / pending")
        lines.append(f"| {s.name} | {fmt(s.credits, 0)} | {grade} | {fmt(s.points)} |")
    lines += [
        "",
        f"- **GPA الحالي / Current GPA:** {fmt(summary['gpa'])} / 4.00"
        + (f" ({points_to_letter(summary['gpa'])})" if summary["gpa"] is not None else ""),
    ]
    if summary["weighted_percent"] is not None:
        lines.append(f"- **النسبة المرجحة / Weighted percentage:** {fmt(summary['weighted_percent'])}%")
    lines.append(
        f"- **الساعات / Credits:** {fmt(summary['done_credits'], 0)} منجزة / done، "
        f"{fmt(summary['remaining_credits'], 0)} باقية / remaining "
        f"(المجموع / total {fmt(summary['total_credits'], 0)})")
    if target is not None:
        plan = needed_average(summary, target)
        needed = plan["needed"]
        messages = {
            "already_guaranteed": f"هدف {fmt(target)} مضمون حتى لو جبت صفر في الباقي 🎉 / target already guaranteed",
            "already_reached": f"هدف {fmt(target)} اتحقق خلاص 🎉 / target already reached",
            "no_remaining": f"مفيش مواد باقية، وهدف {fmt(target)} ما اتحققش / no subjects left and target not reached",
            "impossible": f"هدف {fmt(target)} مستحيل حسابيًا: محتاج متوسط {fmt(needed)} وهو فوق 4.00 / mathematically impossible",
            "achievable": (f"عشان توصل GPA {fmt(target)} محتاج متوسط **{fmt(needed)}** "
                           f"({points_to_letter(needed)}) في المواد الباقية / "
                           f"you need an average of {fmt(needed)} in the remaining subjects"),
        }
        lines.append(f"- **الهدف / Target:** {messages[plan['status']]}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="GPA calculator + target planner (Arabic/English).")
    parser.add_argument("file", help="CSV, TSV, or JSON file with name, credits, grade columns")
    parser.add_argument("--target", help="target GPA to plan for, e.g. 3.5")
    parser.add_argument("--json", action="store_true", help="print a JSON summary instead of Markdown")
    parser.add_argument("-o", "--output", help="write the report to this file")
    args = parser.parse_args(argv)

    try:
        subjects = load_subjects(Path(args.file))
        target = normalize_number(args.target) if args.target else None
        summary = summarize(subjects)
        if target is not None:
            plan = needed_average(summary, target)  # validate early
        else:
            plan = None
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        def num(v):
            return None if v is None else float(v)
        report = json.dumps({
            "gpa": num(summary["gpa"]),
            "weighted_percent": num(summary["weighted_percent"]),
            "done_credits": num(summary["done_credits"]),
            "remaining_credits": num(summary["remaining_credits"]),
            "target": num(target),
            "needed_average": num(plan["needed"]) if plan else None,
            "status": plan["status"] if plan else None,
        }, ensure_ascii=False, indent=2) + "\n"
    else:
        report = render(subjects, summary, target)

    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
        print(f"written to {args.output}")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
