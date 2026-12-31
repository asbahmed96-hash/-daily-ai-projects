"""Run: python3 -m unittest -v"""
import tempfile
import unittest
from pathlib import Path

import attendance


def write_csv(text: str) -> Path:
    fh = tempfile.NamedTemporaryFile(
        "w", suffix=".csv", delete=False, encoding="utf-8")
    fh.write(text)
    fh.close()
    return Path(fh.name)


class TestAttendance(unittest.TestCase):
    def test_arabic_statuses_and_excused_excluded(self):
        rows, problems = attendance.load_rows(write_csv(
            "date,student,status\n"
            "2026-12-01,سارة,حاضر\n"
            "2026-12-02,سارة,بعذر\n"
            "2026-12-03,سارة,غائب\n"))
        self.assertEqual(problems, [])
        s = attendance.summarize(rows, 75)[0]
        # excused day excluded: 1 attended of 2 counted = 50%
        self.assertEqual(s["attendance_pct"], 50.0)
        self.assertTrue(s["warning"])
        self.assertEqual(s["absent_dates"], ["2026-12-03"])

    def test_late_counts_as_attended(self):
        rows, _ = attendance.load_rows(write_csv(
            "date,student,status\n2026-12-01,Omar,late\n"))
        s = attendance.summarize(rows, 75)[0]
        self.assertEqual(s["attendance_pct"], 100.0)
        self.assertFalse(s["warning"])

    def test_bad_rows_reported_not_fatal(self):
        rows, problems = attendance.load_rows(write_csv(
            "date,student,status\n"
            "not-a-date,Omar,present\n"
            "2026-12-01,Omar,sleeping\n"
            "2026-12-01,Omar,present\n"
            "2026-12-01,Omar,absent\n"))  # duplicate day
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(problems), 3)

    def test_missing_columns(self):
        rows, problems = attendance.load_rows(write_csv("a,b\n1,2\n"))
        self.assertEqual(rows, [])
        self.assertTrue(problems)

    def test_sorted_worst_first(self):
        rows, _ = attendance.load_rows(write_csv(
            "date,student,status\n"
            "2026-12-01,Good,present\n"
            "2026-12-01,Bad,absent\n"))
        names = [s["student"] for s in attendance.summarize(rows, 75)]
        self.assertEqual(names, ["Bad", "Good"])


if __name__ == "__main__":
    unittest.main()
