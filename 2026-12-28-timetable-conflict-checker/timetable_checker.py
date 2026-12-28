#!/usr/bin/env python3
"""Timetable conflict checker — فاحص تعارضات الجدول الدراسي.

Reads a weekly timetable from CSV (Arabic or English day names), reports
overlapping classes, lists free gaps inside the school day, and can export
the week as an .ics calendar file. Python standard library only.

CSV columns: day, subject, start, end [, room] [, teacher]
Times are 24-hour HH:MM. Arabic-Indic digits (٠١٢٣) are accepted too.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from pathlib import Path

# Monday=0 ... Sunday=6 (datetime convention)
DAYS = {
    "monday": 0, "mon": 0, "tuesday": 1, "tue": 1, "wednesday": 2, "wed": 2,
    "thursday": 3, "thu": 3, "friday": 4, "fri": 4, "saturday": 5, "sat": 5,
    "sunday": 6, "sun": 6,
    "الاثنين": 0, "الإثنين": 0, "الثلاثاء": 1, "الأربعاء": 2, "الاربعاء": 2,
    "الخميس": 3, "الجمعة": 4, "السبت": 5, "الأحد": 6, "الاحد": 6,
}
DAY_NAMES_AR = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
DAY_NAMES_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


@dataclass
class ClassSession:
    day: int
    subject: str
    start: time
    end: time
    room: str = ""
    teacher: str = ""
    line: int = 0

    @property
    def minutes(self) -> int:
        return (self.end.hour * 60 + self.end.minute) - (self.start.hour * 60 + self.start.minute)

    def label(self) -> str:
        return f"{self.subject} {self.start:%H:%M}-{self.end:%H:%M}"


@dataclass
class Conflict:
    day: int
    first: ClassSession
    second: ClassSession
    overlap_minutes: int


@dataclass
class Report:
    sessions: list[ClassSession] = field(default_factory=list)
    conflicts: list[Conflict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def free_gaps(self, day_start: time, day_end: time, min_gap: int = 30) -> dict[int, list[tuple[time, time]]]:
        """Free gaps of at least min_gap minutes inside [day_start, day_end]."""
        gaps: dict[int, list[tuple[time, time]]] = {}
        for day in sorted({s.day for s in self.sessions}):
            busy = sorted((s for s in self.sessions if s.day == day), key=lambda s: s.start)
            cursor = day_start
            day_gaps = []
            for s in busy:
                if s.start > cursor and _diff(cursor, s.start) >= min_gap:
                    day_gaps.append((cursor, s.start))
                cursor = max(cursor, s.end)
            if day_end > cursor and _diff(cursor, day_end) >= min_gap:
                day_gaps.append((cursor, day_end))
            if day_gaps:
                gaps[day] = day_gaps
        return gaps

    def weekly_minutes(self) -> dict[str, int]:
        totals: dict[str, int] = {}
        for s in self.sessions:
            totals[s.subject] = totals.get(s.subject, 0) + s.minutes
        return dict(sorted(totals.items(), key=lambda kv: -kv[1]))


def _diff(a: time, b: time) -> int:
    return (b.hour * 60 + b.minute) - (a.hour * 60 + a.minute)


def parse_time(raw: str) -> time:
    text = raw.strip().translate(_AR_DIGITS).replace(".", ":")
    parts = text.split(":")
    if len(parts) != 2:
        raise ValueError(f"وقت غير صالح / invalid time: {raw!r} (expected HH:MM)")
    hour, minute = int(parts[0]), int(parts[1])
    return time(hour, minute)  # raises ValueError if out of range


def load_timetable(path: Path) -> Report:
    report = Report()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            report.errors.append("الملف فاضي / empty file")
            return report
        fields = {f.strip().lower(): f for f in reader.fieldnames if f}
        missing = [c for c in ("day", "subject", "start", "end") if c not in fields]
        if missing:
            report.errors.append(f"أعمدة ناقصة / missing columns: {', '.join(missing)}")
            return report
        for lineno, row in enumerate(reader, start=2):
            def get(col: str) -> str:
                return (row.get(fields[col]) or "").strip() if col in fields else ""
            if not any((v or "").strip() for v in row.values()):
                continue  # blank line
            day_key = get("day").lower()
            if day_key not in DAYS:
                report.errors.append(f"سطر {lineno}: يوم غير معروف / unknown day: {get('day')!r}")
                continue
            try:
                start, end = parse_time(get("start")), parse_time(get("end"))
            except ValueError as exc:
                report.errors.append(f"سطر {lineno}: {exc}")
                continue
            if end <= start:
                report.errors.append(
                    f"سطر {lineno}: نهاية {get('subject')!r} قبل بدايتها أو زيها / end must be after start")
                continue
            if not get("subject"):
                report.errors.append(f"سطر {lineno}: المادة فاضية / empty subject")
                continue
            report.sessions.append(ClassSession(
                day=DAYS[day_key], subject=get("subject"), start=start, end=end,
                room=get("room"), teacher=get("teacher"), line=lineno))
    report.conflicts = find_conflicts(report.sessions)
    return report


def find_conflicts(sessions: list[ClassSession]) -> list[Conflict]:
    conflicts = []
    by_day: dict[int, list[ClassSession]] = {}
    for s in sessions:
        by_day.setdefault(s.day, []).append(s)
    for day, day_sessions in by_day.items():
        ordered = sorted(day_sessions, key=lambda s: (s.start, s.end))
        for i, a in enumerate(ordered):
            for b in ordered[i + 1:]:
                if b.start >= a.end:
                    break
                overlap = _diff(b.start, min(a.end, b.end))
                if overlap > 0:
                    conflicts.append(Conflict(day, a, b, overlap))
    return sorted(conflicts, key=lambda c: (c.day, c.first.start))


def to_ics(sessions: list[ClassSession], week_start: date) -> str:
    """Weekly-recurring .ics; week_start is any date in the first week (its Monday is used)."""
    monday = week_start - timedelta(days=week_start.weekday())
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//timetable-conflict-checker//AR//EN"]
    for idx, s in enumerate(sorted(sessions, key=lambda x: (x.day, x.start)), start=1):
        day_date = monday + timedelta(days=s.day)
        dtstart = datetime.combine(day_date, s.start)
        dtend = datetime.combine(day_date, s.end)
        lines += [
            "BEGIN:VEVENT",
            f"UID:session-{idx}@timetable-checker",
            f"DTSTART:{dtstart:%Y%m%dT%H%M%S}",
            f"DTEND:{dtend:%Y%m%dT%H%M%S}",
            "RRULE:FREQ=WEEKLY",
            f"SUMMARY:{s.subject}",
        ]
        if s.room:
            lines.append(f"LOCATION:{s.room}")
        if s.teacher:
            lines.append(f"DESCRIPTION:{s.teacher}")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def format_report(report: Report, day_start: time, day_end: time) -> str:
    out = []
    out.append(f"عدد المحاضرات / sessions: {len(report.sessions)}")
    if report.errors:
        out.append("\n⚠️ أخطاء في الملف / file errors:")
        out += [f"  - {e}" for e in report.errors]
    if report.conflicts:
        out.append(f"\n❌ تعارضات ({len(report.conflicts)}) / conflicts:")
        for c in report.conflicts:
            out.append(f"  - {DAY_NAMES_AR[c.day]}: «{c.first.label()}» × «{c.second.label()}»"
                       f" — تداخل {c.overlap_minutes} دقيقة")
    else:
        out.append("\n✅ مفيش تعارضات / no conflicts")
    gaps = report.free_gaps(day_start, day_end)
    if gaps:
        out.append(f"\n🕐 أوقات فاضية (≥30 دقيقة، من {day_start:%H:%M} لـ {day_end:%H:%M}) / free gaps:")
        for day, day_gaps in gaps.items():
            spans = "، ".join(f"{a:%H:%M}-{b:%H:%M}" for a, b in day_gaps)
            out.append(f"  - {DAY_NAMES_AR[day]}: {spans}")
    totals = report.weekly_minutes()
    if totals:
        out.append("\n📚 ساعات كل مادة أسبوعيًا / weekly hours per subject:")
        for subject, minutes in totals.items():
            out.append(f"  - {subject}: {minutes / 60:g} ساعة")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="فاحص تعارضات الجدول الدراسي / Timetable conflict checker")
    parser.add_argument("csv", type=Path, help="ملف الجدول CSV")
    parser.add_argument("--day-start", default="08:00", help="بداية اليوم الدراسي (افتراضي 08:00)")
    parser.add_argument("--day-end", default="16:00", help="نهاية اليوم الدراسي (افتراضي 16:00)")
    parser.add_argument("--ics", type=Path, help="اكتب ملف تقويم ICS أسبوعي في المسار ده")
    parser.add_argument("--week-start", help="أي تاريخ في أول أسبوع للتقويم YYYY-MM-DD (افتراضي النهاردة)")
    parser.add_argument("--json", action="store_true", help="اطبع النتيجة JSON")
    args = parser.parse_args(argv)

    if not args.csv.exists():
        print(f"الملف مش موجود / file not found: {args.csv}", file=sys.stderr)
        return 2
    try:
        day_start, day_end = parse_time(args.day_start), parse_time(args.day_end)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    report = load_timetable(args.csv)

    if args.json:
        payload = {
            "sessions": len(report.sessions),
            "errors": report.errors,
            "conflicts": [
                {"day": DAY_NAMES_EN[c.day], "first": c.first.label(),
                 "second": c.second.label(), "overlap_minutes": c.overlap_minutes}
                for c in report.conflicts],
            "free_gaps": {
                DAY_NAMES_EN[d]: [f"{a:%H:%M}-{b:%H:%M}" for a, b in g]
                for d, g in report.free_gaps(day_start, day_end).items()},
            "weekly_minutes": report.weekly_minutes(),
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_report(report, day_start, day_end))

    if args.ics:
        week_start = date.fromisoformat(args.week_start) if args.week_start else date.today()
        args.ics.write_text(to_ics(report.sessions, week_start), encoding="utf-8")
        print(f"\n📅 اتكتب التقويم / calendar written: {args.ics}", file=sys.stderr)

    return 1 if (report.conflicts or report.errors) else 0


if __name__ == "__main__":
    raise SystemExit(main())
