import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from study_plan import Subject, build_schedule, to_csv, to_ics, to_markdown

SUBJECTS = [
    Subject("Physics", date(2026, 12, 28), difficulty=5, confidence=2),
    Subject("Python", date(2026, 12, 30), difficulty=3, confidence=4),
    Subject("Math", date(2027, 1, 2), difficulty=4, confidence=3),
]


class BuildScheduleTests(unittest.TestCase):
    def setUp(self):
        self.schedule = build_schedule(SUBJECTS, date(2026, 12, 20), 3)

    def test_no_session_on_or_after_exam(self):
        exams = {s.name: s.exam for s in SUBJECTS}
        for session in self.schedule:
            self.assertLess(session.day, exams[session.subject])

    def test_revision_day_before_each_exam(self):
        for subject in SUBJECTS:
            revisions = [
                s for s in self.schedule
                if s.subject == subject.name and s.kind == "revision"
            ]
            self.assertEqual(len(revisions), 1)
            self.assertEqual((subject.exam - revisions[0].day).days, 1)

    def test_harder_subject_gets_more_sessions(self):
        counts = {}
        for session in self.schedule:
            counts[session.subject] = counts.get(session.subject, 0) + 1
        self.assertGreater(counts["Physics"], counts["Python"])

    def test_daily_cap_respected(self):
        per_day = {}
        for session in self.schedule:
            per_day[session.day] = per_day.get(session.day, 0) + 1
        self.assertTrue(all(n <= 3 for n in per_day.values()))

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            build_schedule(SUBJECTS, date(2027, 1, 2), 3)
        with self.assertRaises(ValueError):
            build_schedule(SUBJECTS, date(2026, 12, 20), 0)


class OutputTests(unittest.TestCase):
    def setUp(self):
        self.schedule = build_schedule(SUBJECTS, date(2026, 12, 20), 3)

    def test_outputs_contain_subjects(self):
        self.assertIn("Physics", to_markdown(self.schedule, SUBJECTS))
        self.assertIn("date,subject,type", to_csv(self.schedule))
        ics = to_ics(self.schedule)
        self.assertIn("BEGIN:VCALENDAR", ics)
        self.assertEqual(ics.count("BEGIN:VEVENT"), len(self.schedule))


if __name__ == "__main__":
    unittest.main()
