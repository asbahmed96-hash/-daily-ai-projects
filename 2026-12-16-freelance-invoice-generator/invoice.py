#!/usr/bin/env python3
"""Freelance invoice generator — مولّد فواتير للمستقلين.

Turns a small JSON file (who you are, who the client is, and the work items)
into a clean, printable HTML invoice. Pure standard library, no dependencies,
works fully offline. Money is handled with Decimal so totals never drift.

Usage:
    python3 invoice.py examples/invoice.json -o invoice.html
    python3 invoice.py examples/invoice.json --lang ar -o invoice.html
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

CENT = Decimal("0.01")

LABELS = {
    "en": {
        "invoice": "Invoice", "from": "From", "billed_to": "Billed to",
        "date": "Date", "due": "Due date", "item": "Item", "qty": "Qty",
        "unit_price": "Unit price", "amount": "Amount", "subtotal": "Subtotal",
        "discount": "Discount", "tax": "Tax", "total": "Total due",
        "notes": "Notes", "thanks": "Thank you for your business!",
        "dir": "ltr",
    },
    "ar": {
        "invoice": "فاتورة", "from": "من", "billed_to": "فاتورة إلى",
        "date": "التاريخ", "due": "تاريخ الاستحقاق", "item": "البند",
        "qty": "الكمية", "unit_price": "سعر الوحدة", "amount": "المبلغ",
        "subtotal": "المجموع الفرعي", "discount": "الخصم",
        "tax": "الضريبة", "total": "الإجمالي المستحق", "notes": "ملاحظات",
        "thanks": "شكرًا لتعاملك معنا!", "dir": "rtl",
    },
}


def money(value) -> Decimal:
    """Parse a number/string into a Decimal rounded to cents."""
    try:
        return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"not a valid amount: {value!r}") from exc


@dataclass
class Item:
    description: str
    quantity: Decimal
    unit_price: Decimal

    @property
    def amount(self) -> Decimal:
        return (self.quantity * self.unit_price).quantize(
            CENT, rounding=ROUND_HALF_UP)


@dataclass
class Invoice:
    number: str
    date: str
    due_date: str = ""
    currency: str = "USD"
    seller: dict = field(default_factory=dict)
    client: dict = field(default_factory=dict)
    items: list = field(default_factory=list)
    discount_percent: Decimal = Decimal("0")
    tax_percent: Decimal = Decimal("0")
    notes: str = ""

    @property
    def subtotal(self) -> Decimal:
        return sum((i.amount for i in self.items), Decimal("0.00"))

    @property
    def discount(self) -> Decimal:
        return (self.subtotal * self.discount_percent / 100).quantize(
            CENT, rounding=ROUND_HALF_UP)

    @property
    def taxable(self) -> Decimal:
        return self.subtotal - self.discount

    @property
    def tax(self) -> Decimal:
        return (self.taxable * self.tax_percent / 100).quantize(
            CENT, rounding=ROUND_HALF_UP)

    @property
    def total(self) -> Decimal:
        return self.taxable + self.tax


def parse_invoice(data: dict) -> Invoice:
    """Validate raw JSON data and build an Invoice. Raises ValueError."""
    if not isinstance(data, dict):
        raise ValueError("invoice JSON must be an object")
    for key in ("number", "date", "items"):
        if key not in data:
            raise ValueError(f"missing required field: {key}")
    if not isinstance(data["items"], list) or not data["items"]:
        raise ValueError("items must be a non-empty list")

    items = []
    for pos, raw in enumerate(data["items"], start=1):
        if not isinstance(raw, dict) or "description" not in raw:
            raise ValueError(f"item {pos}: missing description")
        qty = money(raw.get("quantity", 1))
        price = money(raw.get("unit_price", 0))
        if qty <= 0:
            raise ValueError(f"item {pos}: quantity must be positive")
        if price < 0:
            raise ValueError(f"item {pos}: unit_price cannot be negative")
        items.append(Item(str(raw["description"]), qty, price))

    discount = Decimal(str(data.get("discount_percent", 0)))
    tax = Decimal(str(data.get("tax_percent", 0)))
    if not (0 <= discount <= 100):
        raise ValueError("discount_percent must be between 0 and 100")
    if tax < 0:
        raise ValueError("tax_percent cannot be negative")

    return Invoice(
        number=str(data["number"]),
        date=str(data["date"]),
        due_date=str(data.get("due_date", "")),
        currency=str(data.get("currency", "USD")),
        seller=data.get("seller") or {},
        client=data.get("client") or {},
        items=items,
        discount_percent=discount,
        tax_percent=tax,
        notes=str(data.get("notes", "")),
    )


def _party_block(party: dict) -> str:
    lines = [party.get("name", ""), party.get("email", ""),
             party.get("address", "")]
    return "<br>".join(html.escape(str(x)) for x in lines if x)


def _fmt(amount: Decimal, currency: str) -> str:
    return f"{amount:,.2f} {html.escape(currency)}"


def render_html(inv: Invoice, lang: str = "en") -> str:
    if lang not in LABELS:
        raise ValueError(f"unsupported language: {lang} (use en or ar)")
    t = LABELS[lang]
    rows = "\n".join(
        "<tr>"
        f"<td>{html.escape(i.description)}</td>"
        f"<td class='num'>{i.quantity.normalize():f}</td>"
        f"<td class='num'>{_fmt(i.unit_price, inv.currency)}</td>"
        f"<td class='num'>{_fmt(i.amount, inv.currency)}</td>"
        "</tr>"
        for i in inv.items
    )
    extra = ""
    if inv.discount:
        extra += (f"<tr><td>{t['discount']} ({inv.discount_percent.normalize():f}%)</td>"
                  f"<td class='num'>-{_fmt(inv.discount, inv.currency)}</td></tr>")
    if inv.tax:
        extra += (f"<tr><td>{t['tax']} ({inv.tax_percent.normalize():f}%)</td>"
                  f"<td class='num'>{_fmt(inv.tax, inv.currency)}</td></tr>")
    due = (f"<p>{t['due']}: {html.escape(inv.due_date)}</p>"
           if inv.due_date else "")
    notes = (f"<h3>{t['notes']}</h3><p>{html.escape(inv.notes)}</p>"
             if inv.notes else "")
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{t['dir']}">
<head><meta charset="utf-8">
<title>{t['invoice']} #{html.escape(inv.number)}</title>
<style>
body{{font-family:system-ui,Arial,sans-serif;margin:40px;color:#222}}
table{{width:100%;border-collapse:collapse;margin:20px 0}}
th,td{{border-bottom:1px solid #ddd;padding:8px;text-align:start}}
.num{{text-align:end;font-variant-numeric:tabular-nums}}
.totals{{width:320px;margin-inline-start:auto}}
.total td{{font-weight:bold;font-size:1.15em;border-top:2px solid #222}}
.parties{{display:flex;justify-content:space-between;gap:24px}}
@media print{{body{{margin:16px}}}}
</style></head>
<body>
<h1>{t['invoice']} #{html.escape(inv.number)}</h1>
<p>{t['date']}: {html.escape(inv.date)}</p>{due}
<div class="parties">
<div><h3>{t['from']}</h3><p>{_party_block(inv.seller)}</p></div>
<div><h3>{t['billed_to']}</h3><p>{_party_block(inv.client)}</p></div>
</div>
<table>
<tr><th>{t['item']}</th><th class="num">{t['qty']}</th>
<th class="num">{t['unit_price']}</th><th class="num">{t['amount']}</th></tr>
{rows}
</table>
<table class="totals">
<tr><td>{t['subtotal']}</td><td class="num">{_fmt(inv.subtotal, inv.currency)}</td></tr>
{extra}
<tr class="total"><td>{t['total']}</td>
<td class="num">{_fmt(inv.total, inv.currency)}</td></tr>
</table>
{notes}
<p>{t['thanks']}</p>
</body></html>
"""


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="invoice JSON file")
    parser.add_argument("-o", "--output", default="invoice.html",
                        help="output HTML file (default: invoice.html)")
    parser.add_argument("--lang", choices=sorted(LABELS), default="en",
                        help="invoice language: en or ar")
    args = parser.parse_args(argv)
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        inv = parse_invoice(data)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    Path(args.output).write_text(render_html(inv, args.lang), encoding="utf-8")
    print(f"Wrote {args.output} — total {_fmt(inv.total, inv.currency)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
