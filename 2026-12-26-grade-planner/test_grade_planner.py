#!/usr/bin/env python3
"""Tests for grade_planner — run: python3 -m unittest test_grade_planner -v"""
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from grade_planner import (
    Subject, load_subjects, main, needed_average, normalize_number,
    parse_grade, percent_to_points, summarize,
)


class TestParsing(unittest.TestCase):
    def test_letter_grade(self):
        self.assertEqual(parse_grade("A-"), (Decimal("3.7"), None))

    def test_percentage(self):
        points, percent = parse_grade("82")
        self.assertEqual((points, percent), (Decimal("3.3"), Decimal("82")))

    def test_points_directly(self):
        self.assertEqual(parse_grade("3.7"), (Decimal("3.7"), None))

    def test_arabic_digits(self):
        self.assertEqual(normalize_number("٨٢"), Decimal("82"))
        self.assertEqual(parse_grade("٩٥٪".replace("٪", "%"))[0], Decimal("4.0"))

    def test_percent_bounds(self):
        with self.assertRaises(ValueError):
            percent_to_points(Decimal("101"))


class TestGpa(unittest.TestCase):
    def setUp(self):
        self.subjects = [
            Subject("Programming", Decimal(3), Decimal("4.0")),
            Subject("Physics", Decimal(3), Decimal("3.3"), Decimal(82)),
            Subject("English", Decimal(2), Decimal("3.3")),
            Subject("Math", Decimal(3)),
            Subject("Security", Decimal(2)),
        ]

    def test_gpa_and_credits(self):
        s = summarize(self.subjects)
        # (3*4 + 3*3.3 + 2*3.3) / 8 = 28.5 / 8
        self.assertEqual(s["gpa"], Decimal("3.5625"))
        self.assertEqual(s["done_credits"], Decimal(8))
        self.assertEqual(s["remaining_credits"], Decimal(5))
        self.assertEqual(s["weighted_percent"], Decimal(82))

    def test_needed_average_achievable(self):
        plan = needed_average(summarize(self.subjects), Decimal("3.5"))
        # (3.5*13 - 28.5) / 5 = 3.4
        self.assertEqual(plan, {"status": "achievable", "needed": Decimal("3.4")})

    def test_needed_average_impossible_and_guaranteed(self):
        s = summarize(self.subjects)
        self.assertEqual(needed_average(s, Decimal("4.0"))["status"], "impossible")
        self.assertEqual(needed_average(s, Decimal("2.0"))["status"], "already_guaranteed")

    def test_no_remaining(self):
        done = [Subject("A", Decimal(3), Decimal("3.0"))]
        self.assertEqual(needed_average(summarize(done), Decimal("2.5"))["status"],
                         "already_reached")
        self.assertEqual(needed_average(summarize(done), Decimal("3.5"))["status"],
                         "no_remaining")


class TestFilesAndCli(unittest.TestCase):
    def test_load_csv_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "s.csv"
            csv_path.write_text("name,credits,grade\nMath,3,90\nPhysics,2,\n", encoding="utf-8")
            subjects = load_subjects(csv_path)
            self.assertEqual(len(subjects), 2)
            self.assertFalse(subjects[1].done)

            json_path = Path(tmp) / "s.json"
            json_path.write_text(json.dumps(
                {"subjects": [{"name": "Math", "credits": 3, "grade": "A"}]}), encoding="utf-8")
            self.assertEqual(load_subjects(json_path)[0].points, Decimal("4.0"))

    def test_missing_credits_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("name,credits,grade\nMath,,A\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_subjects(path)

    def test_cli_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "s.csv"
            out = Path(tmp) / "report.json"
            src.write_text("name,credits,grade\nMath,3,A\nPhysics,3,\n", encoding="utf-8")
            self.assertEqual(main([str(src), "--target", "3.5", "--json", "-o", str(out)]), 0)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["gpa"], 4.0)
            self.assertEqual(data["needed_average"], 3.0)
            self.assertEqual(data["status"], "achievable")


if __name__ == "__main__":
    unittest.main()
