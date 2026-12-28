# Timetable Conflict Checker — فاحص تعارضات الجدول الدراسي 🗓️

بيقرأ جدولك الدراسي من ملف CSV ويقولك لو فيه محاضرتين متعارضين في نفس الوقت،
وإيه الأوقات الفاضية في يومك، وكل مادة واخدة كام ساعة في الأسبوع — ويقدر يصدّر
الجدول ملف تقويم `.ics` يتكرر أسبوعيًا في موبايلك.

Reads your weekly timetable from CSV, reports overlapping classes, lists free
gaps in your day, totals weekly hours per subject, and can export a recurring
`.ics` calendar. Arabic and English day names, Arabic-Indic digits (١٣:٣٠)
accepted. Python standard library only — no installs, no API keys.

## التشغيل / Usage

```bash
python3 timetable_checker.py examples/timetable.csv
python3 timetable_checker.py examples/timetable.csv --ics my-week.ics --week-start 2026-12-28
python3 timetable_checker.py examples/timetable.csv --json
python3 timetable_checker.py my.csv --day-start 08:00 --day-end 18:00
```

كود الخروج `0` لو الجدول سليم، و`1` لو فيه تعارض أو خطأ في الملف — مفيد لو
بتشغّله في سكربت أو CI.
Exit code is `0` when clean, `1` on conflicts/file errors.

## صيغة الملف / CSV format

```csv
day,subject,start,end,room,teacher
السبت,فيزياء,09:00,10:30,قاعة 1,د. أ
Monday,Physics,09:00,10:30,Hall 1,Dr. A
```

- `day`: اسم اليوم بالعربي أو الإنجليزي (السبت…الجمعة / Saturday…Friday).
- `start` / `end`: وقت 24 ساعة `HH:MM`، والأرقام العربية (٠١٢٣) شغالة.
- `room` و`teacher` اختياريين.
- محاضرة تبدأ لحظة ما اللي قبلها تخلص مش تعارض.

## مثال / Example output

```text
عدد المحاضرات / sessions: 8

✅ مفيش تعارضات / no conflicts

🕐 أوقات فاضية (≥30 دقيقة، من 08:00 لـ 16:00) / free gaps:
  - الأحد: 08:00-10:30، 12:45-15:00

📚 ساعات كل مادة أسبوعيًا / weekly hours per subject:
  - فيزياء: 1.5 ساعة
```

فيه مثال تاني فيه تعارض مقصود: `examples/timetable-with-conflict.csv`.

## الاختبارات / Tests

```bash
python3 -m pytest tests -q   # أو شغّل دوال test_* بأي test runner
```

## الرخصة / License

MIT — شوف [LICENSE](LICENSE).
