"""Tests for link_in_bio — run with: python3 -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from link_in_bio import ProfileError, load_profile, render  # noqa: E402


def base(**overrides):
    data = {"name": "أحمد", "bio": "طالب IT", "lang": "ar",
            "links": [{"title": "GitHub", "url": "https://github.com/example"}]}
    data.update(overrides)
    return data


class LoadProfileTests(unittest.TestCase):
    def test_valid_arabic_profile(self):
        profile = load_profile(base())
        self.assertEqual(profile["theme"], "midnight")
        self.assertEqual(len(profile["links"]), 1)

    def test_name_is_required(self):
        with self.assertRaises(ProfileError):
            load_profile(base(name="  "))

    def test_javascript_url_is_rejected(self):
        with self.assertRaises(ProfileError):
            load_profile(base(links=[{"title": "x", "url": "javascript:alert(1)"}]))

    def test_unknown_theme_is_rejected(self):
        with self.assertRaises(ProfileError):
            load_profile(base(theme="neon"))

    def test_empty_links_rejected(self):
        with self.assertRaises(ProfileError):
            load_profile(base(links=[]))


class RenderTests(unittest.TestCase):
    def test_rtl_and_link_rendered(self):
        page = render(load_profile(base()))
        self.assertIn('dir="rtl"', page)
        self.assertIn('href="https://github.com/example"', page)
        self.assertIn('rel="noopener noreferrer"', page)

    def test_english_is_ltr(self):
        page = render(load_profile(base(lang="en")))
        self.assertIn('dir="ltr"', page)

    def test_html_is_escaped(self):
        page = render(load_profile(base(name="<script>alert(1)</script>")))
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_featured_link_gets_class(self):
        data = base(links=[{"title": "اطلب", "url": "https://example.com",
                            "featured": True}])
        self.assertIn('class="link featured"', render(load_profile(data)))


if __name__ == "__main__":
    unittest.main()
