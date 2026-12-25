# notes-to-tasks 📝➡️✅

بيحوّل ملاحظات المحاضرات والاجتماعات (بالعربي أو الإنجليزي) لقائمة مهام مرتبة بالأولوية وتاريخ التسليم — بايثون من غير أي مكتبات ولا مفاتيح API، وكل حاجة بتفضل على جهازك.

Turn Arabic/English lecture or meeting notes into a task list sorted by priority and due date — pure Python, no libraries, no API keys, everything stays on your machine.

## بيشتغل إزاي؟ / How it works

بيعتبر السطر مهمة لو هو checkbox لسه ما اتعملش `- [ ]`، أو فيه كلمة بتدل على فعل مطلوب زي: «مطلوب»، «لازم»، «ما تنساش»، `TODO`، `must`... وبعدين:

- بيحدد الأولوية: 🔴 عاجل (كلمة «عاجل»/`urgent`/`!!`)، 🟡 مهم، ⚪ عادي.
- بيطلع تاريخ التسليم من السطر: `2026-12-30` أو `30/12/2026` أو كلمات زي «النهاردة» و«بكرة» و`tomorrow`.
- بيشيل المهام المكررة واللي اتعملت خلاص `- [x]`.
- بيرتب النتيجة: العاجل الأول، وبعده الأقرب في التسليم.

A line is a task if it is an unchecked checkbox or contains an action marker (`مطلوب`, `لازم`, `TODO`, `must`, …). Priority and due dates (ISO, `DD/MM/YYYY`, or words like «بكرة»/`tomorrow`) are detected automatically, duplicates and finished items are dropped, and the result is sorted urgent-first.

## التشغيل / Usage

محتاج بايثون 3.10 أو أحدث بس. / Requires Python 3.10+ only.

```bash
# قائمة مهام Markdown على الشاشة
python3 notes_to_tasks.py examples/notes.txt

# حفظها في ملف، أو بصيغة JSON / CSV
python3 notes_to_tasks.py notes.txt -o tasks.md
python3 notes_to_tasks.py notes.txt --format json
python3 notes_to_tasks.py notes.txt --format csv -o tasks.csv

# أو الصق الملاحظات مباشرة
cat notes.txt | python3 notes_to_tasks.py -
```

## مثال / Example

المدخل (`examples/notes.txt`) فيه سطور زي:

```text
مطلوب: إرسال العقد يوم 28/12/2026 عاجل!!
لازم نراجع صفحة الهبوط بكرة
TODO: update the portfolio with the new project
```

والمخرج (`examples/tasks.md`):

```markdown
# قائمة المهام / Task list

- [ ] إرسال العقد يوم 28/12/2026 عاجل!! (🔴 عاجل) — 📅 2026-12-28
- [ ] لازم نراجع صفحة الهبوط بكرة (⚪ عادي) — 📅 2026-12-26
- [ ] update the portfolio with the new project (⚪ عادي)
```

## الاختبارات / Tests

```bash
python3 -m unittest discover -s tests -v
```

## أفكار تطوير / Ideas

- ربطه بتقويمك أو بملف مهامك اليومي.
- إضافة كلمات مفتاحية خاصة بيك في `ACTION_MARKERS`.
- تحويله لخدمة صغيرة للطلبة والفرق: يبعتوا الملاحظات ويستلموا قائمة مهام جاهزة.

## الرخصة / License

MIT — شوف ملف [LICENSE](LICENSE).
