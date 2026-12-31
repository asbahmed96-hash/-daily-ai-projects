# متتبّع الحضور والغياب — Attendance Tracker

أداة بايثون صغيرة بتحوّل سجل حضور بسيط (CSV) لتقرير واضح: نسبة حضور كل طالب،
مين تحت حد التحذير ومحتاج متابعة، وأيام غيابه بالظبط.
مفيدة للمدرّسين وأصحاب السناتر والكورسات — وكلها على جهازك، من غير مكتبات ولا إنترنت.

A small Python tool that turns a simple attendance CSV into a clear report:
each student's attendance %, who is below your warning threshold, and their
exact absence dates. For teachers, tutoring centers and courses — fully
offline, no third-party libraries.

## التشغيل / Usage

```bash
python3 attendance.py sample-attendance.csv
python3 attendance.py my-class.csv --warn-below 80 --out-dir reports/
```

## صيغة الملف / Input format

```csv
date,student,status
2026-12-01,سارة,حاضر
2026-12-01,عمر,غائب
2026-12-02,سارة,متأخر
```

- `status`: `present` / `absent` / `late` / `excused`
  — أو بالعربي: حاضر / غائب / متأخر / بعذر.
- التأخير بيتحسب حضور، وأيام العذر ما بتدخلش في النسبة أصلًا
  (لا بتفيد ولا بتضر).
- الصفوف الغلط أو المكررة بتتبلغ بسطرها وما بتوقفش التقرير.

Late counts as attended; excused days are excluded from the percentage.
Bad or duplicate rows are reported by line number, never fatal.

## الناتج / Output

- `attendance-report.md` — جدول الحضور + قائمة «محتاجين متابعة» بأيام الغياب
- `attendance-summary.csv` — ملخص جاهز للإكسل
- `attendance-summary.json` — ملخص للبرامج التانية

## مثال / Example

```
$ python3 attendance.py sample-attendance.csv
✅ 3 طالب، 12 سجل — 2 تحت حد التحذير (75%).
```

## الاختبارات / Tests

```bash
python3 -m unittest -v
```

## المتطلبات / Requirements

Python 3.9+ — مكتبة قياسية بس، مفيش أي تثبيت.

## License

MIT — see [LICENSE](LICENSE).
