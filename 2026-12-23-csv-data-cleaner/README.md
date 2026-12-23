# منظّف بيانات CSV — CSV Data Cleaner 🧹

أداة بايثون صغيرة بتنضّف أي ملف CSV ملخبط: بتشيل المسافات الزيادة، الصفوف الفاضية، والصفوف المكررة، وبتحوّل الأرقام العربية (٠١٢٣) لأرقام إنجليزية (0123) لو طلبت، وبتطلّع تقرير JSON يقولك بالظبط إيه اللي اتغيّر. من غير أي مكتبات خارجية.

A small Python tool that cleans a messy CSV file: trims stray spaces, drops empty and duplicate rows, optionally converts Arabic-Indic digits (٠١٢٣) to Western digits (0123), and writes a JSON report of exactly what changed. Standard library only.

## ليه؟ / Why

بيانات المحلات والطلبة والشغل الحر بتيجي غالبًا من إكسل أو واتساب بشكل ملخبط: مسافات زيادة، صفوف مكررة، أرقام عربي وإنجليزي مخلوطة. تنضيفها يدوي بياخد وقت وبيغلّط. الأداة دي بتعملها في ثانية وبتوريك تقرير بالتغييرات — تنفع خدمة تنضيف بيانات لأي محل أو عميل عنده جدول منتجات أو عملاء.

Shop, student and freelance data usually arrives messy from Excel or WhatsApp: stray spaces, duplicate rows, mixed Arabic/Western digits. Cleaning it by hand is slow and error-prone. This tool does it in a second and shows a change report — handy as a data-cleaning service for any shop or client with a product/customer sheet.

## التشغيل / Usage

محتاج بايثون 3.10+ بس. / Python 3.10+ only.

```bash
# تنضيف أساسي: مسافات + فاضي + مكرر
python3 csv_cleaner.py data.csv

# مع تحويل الأرقام العربية وتقرير
python3 csv_cleaner.py data.csv --normalize-digits --report report.json

# كل الخيارات
python3 csv_cleaner.py --help
```

| الخيار | بيعمل إيه |
|---|---|
| `-o, --output` | اسم ملف الخرج (الافتراضي: `<name>_clean.csv`) |
| `--report FILE` | تقرير JSON: صفوف دخلت/طلعت، فاضي ومكرر اتشال، ناقص في كل عمود |
| `--normalize-digits` | يحوّل ٠١٢٣ و۰۱۲۳ إلى 0123 |
| `--drop-empty-columns` | يشيل الأعمدة الفاضية في كل الصفوف |
| `--keep-duplicates` | يسيب الصفوف المكررة زي ما هي |

ملحوظات: الفاصل (`,` أو `;` أو تاب) بيتكشف تلقائيًا، والخرج بترميز يفتح العربي صح في إكسل، والعناوين الفاضية بتتسمى `column_N` والمكررة بتاخد لاحقة `_2`.

Notes: the delimiter (`,` / `;` / tab) is auto-detected, output uses an encoding Excel opens correctly for Arabic, blank headers become `column_N` and duplicates get a `_2` suffix.

## مثال / Example

[`examples/messy.csv`](examples/messy.csv) جدول منتجات ملخبط (6 صفوف)، وبعد:

```bash
python3 csv_cleaner.py examples/messy.csv -o examples/messy_clean.csv \
  --report examples/report.json --normalize-digits
```

النتيجة [`examples/messy_clean.csv`](examples/messy_clean.csv): 3 صفوف نضيفة (اتشال صف فاضي وصفّين مكررين)، والتقرير في [`examples/report.json`](examples/report.json).

## الاختبارات / Tests

```bash
python3 -m unittest discover -s tests -v
```

## الترخيص / License

MIT — شوف [LICENSE](LICENSE).
