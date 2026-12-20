# Smart File Organizer 📁 — منظم ملفات ذكي

أداة بايثون صغيرة بترتب أي فولدر ملخبط (زي Downloads) في فولدرات فرعية
حسب نوع الملف: صور، مستندات، فيديو، صوت، أرشيف، كود، برامج، وأخرى.

A small Python tool that organizes a messy folder (like Downloads) into
subfolders by file type: Images, Documents, Videos, Audio, Archives,
Code, Programs, and Other.

## ليه الأداة دي آمنة؟ / Why it's safe

- **معاينة الأول:** من غير `--apply` الأداة بتعرض الخطة بس ومابتنقلش حاجة.
- **مفيش كتابة فوق ملفات:** لو الاسم موجود أصلًا، الملف الجديد بياخد رقم
  تلقائيًا (`report (1).pdf`) والقديم بيفضل زي ما هو.
- **تراجع كامل:** كل عملية بتتسجل، و`--undo` بيرجع كل ملف لمكانه الأصلي.
- **من غير مكتبات:** بايثون 3.8+ بس، مفيش تثبيت أي حاجة.

- **Preview first:** without `--apply` it only shows the plan.
- **No overwrites:** name collisions get numbered automatically.
- **Full undo:** every move is logged; `--undo` restores everything.
- **Zero dependencies:** Python 3.8+ standard library only.

## التشغيل / Usage

```bash
# معاينة بس — Preview only (nothing moves)
python organizer.py ~/Downloads

# تنفيذ الترتيب — Actually organize
python organizer.py ~/Downloads --apply

# التراجع عن آخر ترتيب — Undo the last organization
python organizer.py ~/Downloads --undo
```

## مثال / Example

```
$ python organizer.py ~/Downloads
  lecture-3.pdf  ->  Documents/lecture-3.pdf
  photo.png      ->  Images/photo.png
  song.mp3       ->  Audio/song.mp3

Audio: 1 file(s), 4.2 MB
Documents: 1 file(s), 1.8 MB
Images: 1 file(s), 640.0 KB

Preview only — nothing was moved. Re-run with --apply to organize 3 file(s).
```

## الاختبارات / Tests

```bash
python -m unittest discover -s tests -v
```

## أفكار للتطوير / Ideas to extend

- ترتيب حسب التاريخ (سنة/شهر) بدل النوع.
- قواعد مخصصة من ملف إعدادات (امتداد معين يروح فولدر معين).
- وضع مراقبة: أي ملف جديد ينزل يترتب لوحده.

## الرخصة / License

MIT — استخدمه وعدّل عليه براحتك.
