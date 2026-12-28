import sys
from datetime import date, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from timetable_checker import (  # noqa: E402
    ClassSession, find_conflicts, load_timetable, parse_time, to_ics,
)

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_parse_time_arabic_digits():
    assert parse_time("١٣:٣٠") == time(13, 30)
    assert parse_time("9:05") == time(9, 5)


def test_clean_timetable_has_no_conflicts():
    report = load_timetable(EXAMPLES / "timetable.csv")
    assert report.errors == []
    assert len(report.sessions) == 8
    assert report.conflicts == []


def test_conflict_and_bad_day_detected():
    report = load_timetable(EXAMPLES / "timetable-with-conflict.csv")
    assert len(report.conflicts) == 1
    assert report.conflicts[0].overlap_minutes == 30
    assert len(report.errors) == 1  # unknown day row
    # Arabic-Indic digits row parsed fine
    assert any(s.subject == "English" and s.start == time(13, 30) for s in report.sessions)


def test_back_to_back_is_not_a_conflict():
    a = ClassSession(day=0, subject="A", start=time(9, 0), end=time(10, 30))
    b = ClassSession(day=0, subject="B", start=time(10, 30), end=time(12, 0))
    assert find_conflicts([a, b]) == []


def test_free_gaps_and_weekly_minutes():
    report = load_timetable(EXAMPLES / "timetable.csv")
    gaps = report.free_gaps(time(8, 0), time(16, 0))
    assert (time(12, 45), time(15, 0)) in gaps[6]  # Sunday lunch gap
    assert report.weekly_minutes()["فيزياء"] == 90


def test_ics_export():
    report = load_timetable(EXAMPLES / "timetable.csv")
    ics = to_ics(report.sessions, date(2026, 12, 28))  # a Monday
    assert ics.count("BEGIN:VEVENT") == 8
    assert "RRULE:FREQ=WEEKLY" in ics
    assert "SUMMARY:فيزياء" in ics
