import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csv_cleaner import clean_csv_text, fix_headers, normalize_digits


class TestCsvCleaner(unittest.TestCase):
    def test_normalize_digits(self):
        self.assertEqual(normalize_digits("السعر ١٢٣ و ۴۵"), "السعر 123 و 45")

    def test_fix_headers_blanks_and_duplicates(self):
        self.assertEqual(fix_headers([" name ", "", "name"]),
                         ["name", "column_2", "name_2"])

    def test_trims_dedupes_and_drops_empty_rows(self):
        text = "name,price\n  قلم , ١٠ \nقلم,١٠\n,\nكراسة,٢٥\n"
        out, report = clean_csv_text(text, digits=True)
        self.assertEqual(out, "name,price\nقلم,10\nكراسة,25\n")
        self.assertEqual(report["empty_rows_removed"], 1)
        self.assertEqual(report["duplicate_rows_removed"], 1)
        self.assertEqual(report["rows_out"], 2)

    def test_keep_duplicates_option(self):
        out, report = clean_csv_text("a\n1\n1\n", dedupe=False)
        self.assertEqual(out, "a\n1\n1\n")
        self.assertEqual(report["duplicate_rows_removed"], 0)

    def test_drop_empty_columns_and_missing_report(self):
        out, report = clean_csv_text("a,b,c\n1,,3\n,,\n", drop_empty_columns=True)
        self.assertEqual(out, "a,c\n1,3\n")
        self.assertEqual(report["columns_dropped"], ["b"])

    def test_semicolon_delimiter_detected(self):
        out, report = clean_csv_text("name;qty\nقلم;2\n")
        self.assertEqual(report["delimiter_detected"], ";")
        self.assertEqual(out, "name,qty\nقلم,2\n")

    def test_short_rows_padded(self):
        out, report = clean_csv_text("a,b\n1\n")
        self.assertEqual(out, "a,b\n1,\n")
        self.assertEqual(report["missing_per_column"], {"a": 0, "b": 1})

    def test_empty_file_raises(self):
        with self.assertRaises(ValueError):
            clean_csv_text("")


if __name__ == "__main__":
    unittest.main()
