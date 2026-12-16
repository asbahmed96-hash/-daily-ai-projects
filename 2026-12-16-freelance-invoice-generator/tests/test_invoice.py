import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from invoice import parse_invoice, render_html  # noqa: E402

BASE = {
    "number": "1", "date": "2026-12-16", "currency": "USD",
    "seller": {"name": "Me"}, "client": {"name": "Client"},
    "items": [
        {"description": "Design", "quantity": 1, "unit_price": 120},
        {"description": "Posts", "quantity": 10, "unit_price": 8},
        {"description": "Hours", "quantity": 2.5, "unit_price": 20},
    ],
}


def test_totals_with_discount():
    inv = parse_invoice({**BASE, "discount_percent": 10})
    assert inv.subtotal == Decimal("250.00")
    assert inv.discount == Decimal("25.00")
    assert inv.total == Decimal("225.00")


def test_tax_applies_after_discount():
    inv = parse_invoice({**BASE, "discount_percent": 10, "tax_percent": 14})
    assert inv.tax == Decimal("31.50")  # 14% of 225
    assert inv.total == Decimal("256.50")


def test_decimal_money_no_float_drift():
    data = {**BASE, "items": [
        {"description": "x", "quantity": 3, "unit_price": 0.1}]}
    assert parse_invoice(data).total == Decimal("0.30")


def test_render_arabic_rtl_and_escaping():
    data = {**BASE, "client": {"name": "<script>alert(1)</script>"}}
    page = render_html(parse_invoice(data), lang="ar")
    assert 'dir="rtl"' in page and "فاتورة" in page
    assert "<script>alert" not in page  # escaped, not injected


def test_validation_errors():
    for bad in ({}, {**BASE, "items": []},
                {**BASE, "items": [{"description": "x", "quantity": 0,
                                    "unit_price": 5}]},
                {**BASE, "discount_percent": 150}):
        try:
            parse_invoice(bad)
        except ValueError:
            continue
        raise AssertionError(f"expected ValueError for {bad}")
