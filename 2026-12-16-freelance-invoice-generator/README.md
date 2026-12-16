# Freelance Invoice Generator 🧾

## بالعربي

أداة بايثون صغيرة للمستقلين: تكتب بيانات الفاتورة في ملف JSON بسيط، وهي
تطلّع لك فاتورة HTML نظيفة جاهزة للطباعة أو الحفظ PDF من المتصفح،
بالإنجليزي أو بالعربي (اتجاه RTL). بتحسب المجموع والخصم والضريبة
بـ `Decimal` عشان الفلوس ما تخسرش كسور بسبب أخطاء الفاصلة العائمة.
بتشتغل من غير أي مكتبات خارجية ومن غير إنترنت.

### التشغيل

```bash
python3 invoice.py examples/invoice.json -o invoice.html
python3 invoice.py examples/invoice.json --lang ar -o invoice-ar.html
```

افتح الملف الناتج في المتصفح واطبعه أو احفظه PDF (`Ctrl+P`).

### شكل ملف JSON

شوف `examples/invoice.json`: رقم الفاتورة وتاريخها وتاريخ الاستحقاق،
العملة، بياناتك (`seller`) وبيانات العميل (`client`)، وبنود الشغل
(`items`: وصف وكمية وسعر وحدة)، ونسبة خصم (`discount_percent`)
ونسبة ضريبة (`tax_percent`) اختيارية، وملاحظات (`notes`).
الضريبة بتتحسب بعد الخصم.

مثال الناتج: بنود بـ 250 دولار وخصم 10% = إجمالي **225.00 USD**.

### الاختبارات

```bash
python3 -m pytest tests/ -q
```

## English

A tiny Python tool for freelancers: describe an invoice in a small JSON
file and get a clean, printable HTML invoice (print or save as PDF from
your browser), in English or Arabic (RTL). Totals, discount, and tax are
computed with `Decimal` so money never drifts from float rounding.
Zero dependencies, fully offline.

### Run it

```bash
python3 invoice.py examples/invoice.json -o invoice.html
python3 invoice.py examples/invoice.json --lang ar -o invoice-ar.html
```

### Input format

See `examples/invoice.json`: invoice number, date, optional due date,
currency, `seller` and `client` blocks, work `items` (description,
quantity, unit price), optional `discount_percent` and `tax_percent`
(tax is applied after the discount), and free-text `notes`.

Example output: 250 USD of items with a 10% discount = **225.00 USD** total.

### Tests

```bash
python3 -m pytest tests/ -q
```

## License

MIT — see [LICENSE](LICENSE).
