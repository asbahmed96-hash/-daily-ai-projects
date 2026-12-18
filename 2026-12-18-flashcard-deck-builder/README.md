# 🃏 مولّد بطاقات المذاكرة — Flashcard Deck Builder

حوّل ملاحظاتك المكتوبة في ملف CSV بسيط لبطاقات مذاكرة (Flashcards) جاهزة:
صفحة HTML تطبعها وتقصّها، وملف تستورده في Anki على طول — من غير أي مكتبات.

Turn a simple CSV of your notes into flashcards: a printable HTML deck plus
an Anki-ready import file. Pure Python standard library, no installs.

## بيعمل إيه؟ / Features

- 📥 بيقرأ CSV أو TSV بأعمدة `front,back,tags` (أو `question,answer`) — وبيفهم عناوين عربي كمان
- 🖨️ بيطلّع `flashcards.html`: وشوش الأسئلة وبعدها الضهر بالإجابات، مرقّمة وجاهزة للطباعة والقص
- 📱 بيطلّع `anki.tsv` جاهز للاستيراد في Anki (File ← Import) بالتصنيفات بتاعته
- 🗂️ بيطلّع `deck.json` لو عايز تستخدم البطاقات في مشروع تاني
- ✅ بيوقفك لو فيه بطاقة ناقصة أو سؤال مكرر، وبيقولك رقم السطر بالظبط
- 🔀 `--shuffle` بيخلط الترتيب برقم ثابت، فالنتيجة تتكرر زي ما هي كل مرة
- 🔒 النص بيتهرّب (escaping) قبل ما يدخل HTML، فمفيش كود غريب يتنفذ في الصفحة

- Reads CSV/TSV with `front,back,tags` (or `question,answer`, Arabic headers too)
- Outputs a printable, numbered HTML deck (fronts, then backs)
- Outputs an Anki-importable TSV with tags, plus structured JSON
- Rejects empty or duplicate cards with exact line numbers
- Seeded shuffle for reproducible order; all text is HTML-escaped

## إزاي تشغّله / How to run

محتاج Python 3.10+ بس:

```bash
python3 flashcards.py examples/cards.csv --title "بايثون وإنجليزي" -o deck
```

هيطلع فولدر `deck/` فيه `flashcards.html` و `anki.tsv` و `deck.json`.

## شكل الملف / Input format

```csv
front,back,tags
variable,متغير — اسم بيخزن قيمة,python;basics
deadline,الموعد النهائي لتسليم الشغل,english;freelance
```

التصنيفات بتتفصل بـ `;` أو `|`. شوف مثال كامل في
[`examples/cards.csv`](examples/cards.csv) وناتجه في [`examples/deck/`](examples/deck/).

Tags are separated with `;` or `|`. See the full example in
[`examples/cards.csv`](examples/cards.csv) and its output in
[`examples/deck/`](examples/deck/).

## الاختبارات / Tests

```bash
python3 -m unittest discover -s tests -v
```

## الملفات / Files

| الملف | وظيفته |
|---|---|
| `flashcards.py` | الأداة كلها (قراءة، تحقق، تصدير HTML/Anki/JSON) |
| `examples/cards.csv` | مثال جاهز للتجربة |
| `examples/deck/` | ناتج تشغيل المثال |
| `tests/test_flashcards.py` | الاختبارات |

## الرخصة / License

MIT — شوف ملف [LICENSE](LICENSE).
