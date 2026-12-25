import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from notes_to_tasks import extract_tasks, to_csv, to_markdown

TODAY = date(2026, 12, 25)
NOTES = """محاضرة النهاردة كانت عن المصفوفات
- [ ] أراجع أمثلة الشابتر
- [x] خلصت واجب الأسبوع اللي فات
مطلوب: تسليم التكليف يوم 30/12/2026 عاجل!!
لازم أذاكر الفيزياء بكرة
TODO: send the report tomorrow
سطر عادي مش مهمة خالص
مطلوب: تسليم التكليف يوم 30/12/2026 عاجل!!
"""


class ExtractTasksTest(unittest.TestCase):
    def setUp(self):
        self.tasks = extract_tasks(NOTES, today=TODAY)

    def test_finds_only_tasks_and_dedupes(self):
        self.assertEqual(len(self.tasks), 4)  # done + plain line + duplicate dropped

    def test_urgent_first_with_due_date(self):
        first = self.tasks[0]
        self.assertEqual(first.priority, "urgent")
        self.assertEqual(first.due, "2026-12-30")
        self.assertIn("تسليم التكليف", first.title)
        self.assertNotIn("مطلوب", first.title)

    def test_relative_dates_arabic_and_english(self):
        dues = {t.title: t.due for t in self.tasks}
        self.assertTrue(any(d == "2026-12-26" for d in dues.values()))

    def test_iso_date_and_invalid_date(self):
        tasks = extract_tasks("لازم أسلّم المشروع 2027-01-05\n"
                              "لازم أراجع حاجة 2027-13-40", today=TODAY)
        self.assertEqual(tasks[0].due, "2027-01-05")
        self.assertIsNone(tasks[1].due)

    def test_renderers(self):
        self.assertIn("- [ ]", to_markdown(self.tasks))
        self.assertIn("title,priority,due,source_line", to_csv(self.tasks))
        self.assertIn("No tasks found", to_markdown([]))


if __name__ == "__main__":
    unittest.main()
