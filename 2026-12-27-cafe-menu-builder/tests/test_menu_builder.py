import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from menu_builder import format_price, render_html, validate_menu


def sample():
    return {
        "name": "Test Cafe",
        "lang": "en",
        "currency": "EGP",
        "categories": [{
            "title": "Drinks",
            "items": [
                {"name": "Latte", "price": 65.5, "popular": True},
                {"name": "<script>alert(1)</script>", "price": 10, "available": False},
            ],
        }],
    }


class MenuBuilderTests(unittest.TestCase):
    def test_valid_menu_renders_rtl_for_arabic(self):
        data = sample()
        data["lang"] = "ar"
        page = render_html(validate_menu(data))
        self.assertIn('dir="rtl"', page)
        self.assertIn("الأكثر طلبًا", page)

    def test_html_is_escaped(self):
        page = render_html(validate_menu(sample()))
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_unavailable_item_is_marked(self):
        page = render_html(validate_menu(sample()))
        self.assertIn("item unavailable", page)
        self.assertIn("Currently unavailable", page)

    def test_price_formatting(self):
        self.assertEqual(format_price(Decimal("65.50"), "EGP"), "65.5 EGP")
        self.assertEqual(format_price(Decimal("1000"), "EGP"), "1,000 EGP")

    def test_duplicate_item_rejected(self):
        data = sample()
        data["categories"][0]["items"].append({"name": "latte", "price": 1})
        with self.assertRaises(ValueError):
            validate_menu(data)

    def test_negative_and_missing_price_rejected(self):
        data = sample()
        data["categories"][0]["items"][0]["price"] = -5
        with self.assertRaises(ValueError):
            validate_menu(data)
        data = sample()
        del data["categories"][0]["items"][0]["price"]
        with self.assertRaises(ValueError):
            validate_menu(data)


if __name__ == "__main__":
    unittest.main()
