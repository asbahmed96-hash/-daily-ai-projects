# 📚 مولّد خطة المذاكرة — Study Plan Generator

أداة بايثون بسيطة بتعملك خطة مذاكرة يوم بيوم قبل الامتحانات: تدّيها موادك وتاريخ امتحان كل مادة وصعوبتها ومدى ثقتك فيها، وهي توزّع جلسات المذاكرة على الأيام — المادة الأصعب واللي ثقتك فيها أقل تاخد جلسات أكتر — وتحجز اليوم اللي قبل كل امتحان للمراجعة النهائية.

A small Python tool that builds a day-by-day study plan before your exams. Give it your subjects, exam dates, difficulty, and your confidence in each one; it spreads study sessions across the days — harder subjects you feel less confident about get more sessions — and reserves the day before each exam for final revision.

## بيطلّع إيه؟ / What it produces

- `schedule.md` — جدول مقروء يفتح في أي مكان
- `schedule.csv` — يفتح في Excel أو Google Sheets
- `schedule.ics` — تستورده في Google Calendar أو تقويم موبايلك، كل جلسة حدث لوحده

## التشغيل / Usage

محتاج Python 3.10 أو أحدث بس، من غير أي مكتبات خارجية.
Requires Python 3.10+, no third-party packages.

1. اعمل ملف JSON بموادك (شوف `examples/subjects.json`):

```json
{
  "subjects": [
    {"name": "Physics", "exam": "2026-12-28", "difficulty": 5, "confidence": 2},
    {"name": "Python",  "exam": "2026-12-30", "difficulty": 3, "confidence": 4}
  ]
}
```

- `difficulty`: صعوبة المادة من 1 (سهلة) لـ 5 (صعبة)
- `confidence`: ثقتك فيها من 1 (تايه) لـ 5 (واثق)

2. شغّل الأداة:

```bash
python3 study_plan.py examples/subjects.json --start 2026-12-20 --sessions-per-day 3 --out plan
```

- `--start`: أول يوم مذاكرة (الافتراضي: النهاردة)
- `--sessions-per-day`: عدد جلسات المذاكرة في اليوم (الافتراضي: 3)
- `--out`: فولدر الناتج (الافتراضي: `plan/`)

## مثال / Example

الناتج الجاهز من ملف المثال موجود في `examples/plan/` — افتح `examples/plan/schedule.md` وشوف الجدول.

## الاختبارات / Tests

```bash
python3 -m unittest discover -s tests -v
```

## الترخيص / License

MIT — شوف ملف [LICENSE](LICENSE).
