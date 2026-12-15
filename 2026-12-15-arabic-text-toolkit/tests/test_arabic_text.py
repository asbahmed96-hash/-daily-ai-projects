"""Tests for arabic_text — run: python3 -m unittest discover -s tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from arabic_text import (  # noqa: E402
    convert_digits,
    extract,
    keywords,
    normalize,
    remove_diacritics,
    slugify,
    stats,
)


class TestNormalize(unittest.TestCase):
    def test_removes_diacritics(self):
        self.assertEqual(remove_diacritics("السَّلَامُ عَلَيْكُمْ"), "السلام عليكم")

    def test_unifies_alef_and_ya(self):
        self.assertEqual(normalize("أحمد وإبراهيم على"), "احمد وابراهيم علي")

    def test_removes_tatweel(self):
        self.assertEqual(normalize("الســـلام"), "السلام")

    def test_teh_marbuta_opt_in(self):
        self.assertEqual(normalize("مدرسة"), "مدرسة")
        self.assertEqual(normalize("مدرسة", teh_marbuta=True), "مدرسه")

    def test_collapses_spaces(self):
        self.assertEqual(normalize("كلمة    كلمة"), "كلمة كلمة")


class TestDigits(unittest.TestCase):
    def test_to_western(self):
        self.assertEqual(convert_digits("السنة ٢٠٢٦"), "السنة 2026")

    def test_to_arabic(self):
        self.assertEqual(convert_digits("year 2026", to="arabic"), "year ٢٠٢٦")

    def test_bad_target(self):
        with self.assertRaises(ValueError):
            convert_digits("123", to="roman")


class TestStatsAndKeywords(unittest.TestCase):
    TEXT = "بايثون لغة سهلة. بايثون مفيدة للطلبة! هل بايثون صعبة؟"

    def test_stats(self):
        result = stats(self.TEXT)
        self.assertEqual(result["words"], 9)
        self.assertEqual(result["sentences"], 3)
        self.assertGreater(result["reading_minutes"], 0)

    def test_keywords_skip_stopwords(self):
        top = keywords("الذكاء الاصطناعي في التعليم والذكاء الاصطناعي في الشغل")
        words_only = [w for w, _ in top]
        self.assertIn("الذكاء", words_only)
        self.assertNotIn("في", words_only)
        self.assertEqual(dict(top)["الذكاء"], 2)


class TestSlugAndExtract(unittest.TestCase):
    def test_slug_arabic_title(self):
        slug = slugify("تعلم بايثون من الصفر")
        self.assertRegex(slug, r"^[a-z0-9-]+$")
        self.assertIn("baythwn", slug)

    def test_slug_mixed(self):
        self.assertEqual(slugify("Python 101 للمبتدئين"), "python-101-llmbtdyyn")

    def test_extract(self):
        found = extract("راسلني a@b.com أو زور https://example.com #تعلم @ahmed")
        self.assertEqual(found["emails"], ["a@b.com"])
        self.assertEqual(found["urls"], ["https://example.com"])
        self.assertEqual(found["hashtags"], ["#تعلم"])
        self.assertEqual(found["mentions"], ["@ahmed"])


if __name__ == "__main__":
    unittest.main()
