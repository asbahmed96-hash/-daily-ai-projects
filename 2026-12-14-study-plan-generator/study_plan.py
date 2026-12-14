#!/usr/bin/env python3
"""Study Plan Generator — مولّد خطة مذاكرة قبل الامتحانات.

Reads a small JSON file describing your subjects and exam dates, then
builds a day-by-day study schedule that gives harder subjects and
subjects you feel less confident about more sessions. The last day
before each exam is reserved for a final revision of that subject.

Outputs (into the folder you choose):
  - schedule.md   readable table you can open anywhere
  - schedule.csv  open it in Excel / Google Sheets
  - schedule.ics  import it into Google Calendar / your phone calendar

No third-party packages needed — Python 3.10+ standard library only.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


@dataclass(frozen=True)
class Subject:
    name: str
    exam: date
    difficulty: int = 3   # 1 (easy) .. 5 (hard)
    confidence: int = 3   # 1 (lost) .. 5 (confident)

    @property
    def weight(self) -> int:
        """Harder + less confident => more study sessions."""
        return self.difficulty * (6 - self.confidence)


@dataclass(frozen=True)
class Session:
    day: date
    subject: str
    kind: str  # "study" or "revision"


def load_subjects(path: Path) -> list[Subject]:
    data = json.loads(path.read_text(encoding="utf-8"))
    subjects = []
    for item in data["subjects"]:
        subject = Subject(
            name=str(item["name"]).strip(),
            exam=date.fromisoformat(item["exam"]),
            difficulty=int(item.get("difficulty", 3)),
            confidence=int(item.get("confidence", 3)),
        )
        if not subject.name:
            raise ValueError("A subject has an empty name.")
        if not (1 <= subject.difficulty <= 5 and 1 <= subject.confidence <= 5):
            raise ValueError(
                f"{subject.name}: difficulty and confidence must be 1..5."
            )
        subjects.append(subject)
    if not subjects:
        raise ValueError("No subjects found in the input file.")
    return subjects


def build_schedule(
    subjects: list[Subject],
    start: date,
    sessions_per_day: int = 3,
) -> list[Session]:
    """Spread study sessions from ``start`` until each exam.

    Rules:
    - No studying a subject on/after its exam day.
    - The day before an exam is a revision session for that subject
      (it uses one of that day's slots).
    - Remaining slots go to the eligible subject with the highest
      weight that has received the fewest sessions so far, which
      naturally rotates subjects instead of cramming one.
    """
    if sessions_per_day < 1:
        raise ValueError("sessions_per_day must be at least 1.")
    last_exam = max(s.exam for s in subjects)
    if start >= last_exam:
        raise ValueError("Start date must be before the last exam date.")

    counts: dict[str, int] = {s.name: 0 for s in subjects}
    schedule: list[Session] = []
    day = start
    while day < last_exam:
        slots = sessions_per_day

        # 1) Final revisions for tomorrow's exams.
        for subject in subjects:
            if slots == 0:
                break
            if subject.exam - timedelta(days=1) == day:
                schedule.append(Session(day, subject.name, "revision"))
                counts[subject.name] += 1
                slots -= 1

        # 2) Regular study for subjects whose exam is still ahead
        #    (not tomorrow — tomorrow's exam only gets revision today).
        eligible = [s for s in subjects if s.exam > day + timedelta(days=1)]
        while slots > 0 and eligible:
            pick = max(
                eligible,
                key=lambda s: (s.weight / (counts[s.name] + 1), s.weight),
            )
            schedule.append(Session(day, pick.name, "study"))
            counts[pick.name] += 1
            slots -= 1

        day += timedelta(days=1)

    return schedule


def to_markdown(schedule: list[Session], subjects: list[Subject]) -> str:
    lines = ["# 📚 خطة المذاكرة / Study Plan", ""]
    lines.append("## الامتحانات / Exams")
    lines.append("")
    lines.append("| المادة / Subject | تاريخ الامتحان / Exam date |")
    lines.append("|---|---|")
    for s in sorted(subjects, key=lambda s: s.exam):
        lines.append(f"| {s.name} | {s.exam.isoformat()} |")
    lines.append("")
    lines.append("## الجدول اليومي / Daily schedule")
    lines.append("")
    lines.append("| اليوم / Day | الجلسات / Sessions |")
    lines.append("|---|---|")
    by_day: dict[date, list[Session]] = {}
    for session in schedule:
        by_day.setdefault(session.day, []).append(session)
    for day in sorted(by_day):
        cells = []
        for session in by_day[day]:
            label = "مراجعة نهائية 🔁" if session.kind == "revision" else "مذاكرة"
            cells.append(f"{session.subject} ({label})")
        lines.append(f"| {day.isoformat()} ({day.strftime('%a')}) | {' ← '.join(cells)} |")
    lines.append("")
    return "\n".join(lines)


def to_csv(schedule: list[Session]) -> str:
    import io

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["date", "subject", "type"])
    for session in schedule:
        writer.writerow([session.day.isoformat(), session.subject, session.kind])
    return buffer.getvalue()


def to_ics(schedule: list[Session], start_hour: int = 16, minutes: int = 50) -> str:
    """One calendar event per session, back-to-back from ``start_hour``."""
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//study-plan-generator//EN",
    ]
    by_day: dict[date, list[Session]] = {}
    for session in schedule:
        by_day.setdefault(session.day, []).append(session)
    for day in sorted(by_day):
        for index, session in enumerate(by_day[day]):
            start_min = start_hour * 60 + index * (minutes + 10)
            end_min = start_min + minutes
            fmt = lambda m: f"{day.strftime('%Y%m%d')}T{m // 60:02d}{m % 60:02d}00"
            title = (
                f"مراجعة نهائية: {session.subject}"
                if session.kind == "revision"
                else f"مذاكرة: {session.subject}"
            )
            lines += [
                "BEGIN:VEVENT",
                f"UID:{day.isoformat()}-{index}-{session.subject}@study-plan-generator",
                f"DTSTART:{fmt(start_min)}",
                f"DTEND:{fmt(end_min)}",
                f"SUMMARY:{title}",
                "END:VEVENT",
            ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate a day-by-day study plan before your exams."
    )
    parser.add_argument("input", help="JSON file with your subjects (see examples/)")
    parser.add_argument("--start", help="First study day, YYYY-MM-DD (default: today)")
    parser.add_argument("--sessions-per-day", type=int, default=3,
                        help="Study sessions per day (default: 3)")
    parser.add_argument("--out", default="plan",
                        help="Output folder (default: plan/)")
    args = parser.parse_args(argv)

    try:
        subjects = load_subjects(Path(args.input))
        start = date.fromisoformat(args.start) if args.start else date.today()
        schedule = build_schedule(subjects, start, args.sessions_per_day)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "schedule.md").write_text(to_markdown(schedule, subjects), encoding="utf-8")
    (out / "schedule.csv").write_text(to_csv(schedule), encoding="utf-8")
    (out / "schedule.ics").write_text(to_ics(schedule), encoding="utf-8")

    print(f"Done: {len(schedule)} sessions for {len(subjects)} subjects.")
    print(f"Files written to {out}/ (schedule.md, schedule.csv, schedule.ics)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
