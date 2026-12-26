# Grade Planner — حاسبة GPA ومخطّط الهدف 🎓

بيحسب الـ GPA الحالي من موادك وساعاتها، وبيجاوب على أهم سؤال قبل النتيجة:
**«محتاج أجيب كام في المواد الباقية عشان أوصل للـ GPA اللي أنا عايزه؟»**
ولو الهدف مستحيل حسابيًا أو مضمون خلاص، بيقولك صراحة بدل ما يديك رقم وهمي.

Calculates your current weighted GPA from your subjects and credit hours, and
answers the big question: **"what average do I need in my remaining subjects
to reach my target GPA?"** — including honestly telling you when the target
is already guaranteed or mathematically impossible.

## المميزات / Features

- 📥 بيقرأ المواد من **CSV أو TSV أو JSON** — الاسم، الساعات، والدرجة.
- 🔤 الدرجة بأي صيغة: حرف (`A-`)، نسبة (`82` أو `82%`)، أو نقاط مباشرة (`3.7`)،
  وحتى بالأرقام العربية (`٨٢`).
- 📊 GPA مرجّح بالساعات على مقياس 4.0 + النسبة المئوية المرجّحة.
- 🎯 تخطيط الهدف: المتوسط المطلوب في المواد الباقية، مع حالات «مضمون» و«مستحيل».
- 📄 التقرير Markdown بالعربي والإنجليزي، أو JSON للاستخدام في أدوات تانية.
- 🐍 بايثون بس، من غير أي مكتبات خارجية ولا مفاتيح API. حسابات `Decimal` دقيقة.

## التشغيل / Usage

```bash
# تقرير كامل مع هدف GPA 3.5
python3 grade_planner.py examples/subjects.csv --target 3.5

# من غير هدف: الـ GPA الحالي بس
python3 grade_planner.py examples/subjects.csv

# مخرجات JSON وحفظ في ملف
python3 grade_planner.py examples/subjects.csv --target 3.5 --json -o report.json
```

### صيغة الملف / Input format

CSV بأعمدة `name,credits,grade` — سيب الدرجة فاضية للمواد اللي لسه ما اتاخدتش:

```csv
name,credits,grade
Programming Basics,3,A
Physics,3,82
Math,3,
```

أو JSON: `{"subjects": [{"name": "Math", "credits": 3, "grade": "A"}]}`

### مثال على الناتج / Example output

```markdown
| المادة / Subject | الساعات / Credits | الدرجة / Grade | النقاط / Points |
|---|---|---|---|
| Programming Basics | 3 | A | 4.00 |
| Physics | 3 | 82% | 3.30 |
| English | 2 | B+ | 3.30 |
| Math | 3 | لسه / pending | - |
| Cyber Security | 2 | لسه / pending | - |

- **GPA الحالي / Current GPA:** 3.56 / 4.00 (A-)
- **النسبة المرجحة / Weighted percentage:** 82.00%
- **الساعات / Credits:** 8 منجزة / done، 5 باقية / remaining (المجموع / total 13)
- **الهدف / Target:** عشان توصل GPA 3.50 محتاج متوسط **3.40** (B+) في المواد الباقية
```

## تحويل النسبة لنقاط / Percentage → points

| النسبة | النقاط | | النسبة | النقاط |
|---|---|---|---|---|
| 90–100 | 4.0 | | 65–69 | 2.3 |
| 85–89 | 3.7 | | 60–64 | 2.0 |
| 80–84 | 3.3 | | 55–59 | 1.7 |
| 75–79 | 3.0 | | 50–54 | 1.3 |
| 70–74 | 2.7 | | 45–49 | 1.0 |
| | | | أقل من 45 | 0.0 |

> الجدول ده تقريبي وشائع في جامعات كتير — لو جامعتك بتستخدم مقياس مختلف،
> عدّل دالة `percent_to_points` في أول الملف.

## الاختبارات / Tests

```bash
python3 -m unittest test_grade_planner -v
```

## الترخيص / License

MIT — شوف ملف [LICENSE](LICENSE).
