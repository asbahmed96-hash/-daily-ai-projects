# Arabic Text Toolkit 🧰

أداة بايثون صغيرة بتنضّف النص العربي وتجهّزه للبحث والنشر: بتشيل التشكيل والتطويل، توحّد صور الألف والياء، تحوّل الأرقام بين العربي والغربي، تحسب إحصائيات ووقت قراءة وكلمات مفتاحية، وتعمل URL slug من عنوان عربي.
A small pure-Python toolkit to clean Arabic text for search and publishing: strip diacritics/tatweel, unify alef/ya forms, convert Arabic-Indic ↔ Western digits, compute stats/reading time/keywords, and slugify Arabic titles.

من غير أي مكتبات خارجية — Python 3.10+ بس.
No external dependencies — just Python 3.10+.

## ليه ممكن تحتاجها؟ / Why?

- عندك محاضرات أو بوستات عربي وعايز تبحث فيها من غير ما التشكيل أو اختلاف «أ/إ/ا» يبوّظ النتايج.
- بتعمل موقع أو مدونة وعايز روابط (slugs) لاتينية من عناوين عربية.
- بتجهّز محتوى وعايز تعرف عدد الكلمات ووقت القراءة وأكتر كلمات مكررة.
- Search Arabic text reliably, generate Latin URL slugs from Arabic titles, and get word counts, reading time, and keywords for content.

## التشغيل / Usage

```bash
# تنضيف نص (تشكيل + تطويل + توحيد حروف)
python3 arabic_text.py clean examples/sample.txt
python3 arabic_text.py clean article.txt -o article_clean.txt
python3 arabic_text.py clean article.txt --teh-marbuta   # ة -> ه كمان

# تحويل الأرقام
echo "السعر ٥٠٠ جنيه" | python3 arabic_text.py digits          # السعر 500 جنيه
echo "year 2026" | python3 arabic_text.py digits --to arabic   # year ٢٠٢٦

# إحصائيات ووقت قراءة (JSON)
python3 arabic_text.py stats examples/sample.txt

# كلمات مفتاحية
python3 arabic_text.py keywords examples/sample.txt --top 5

# استخراج إيميلات وروابط وهاشتاجات ومنشنز
python3 arabic_text.py extract examples/sample.txt

# عنوان عربي -> URL slug
python3 arabic_text.py slug "تعلم الذكاء الاصطناعي من الصفر"
# talm-aldhka-alastnaay-mn-alsfr
```

## مثال / Example

قبل التنضيف (`examples/sample.txt`):

```text
السَّلَامُ عَلَيْكُمْ ورحمة الله وبركاته، أهلاً بيكم في قناة تعليم الذكاء الاصطناعي.
```

بعد التنضيف (`examples/sample_cleaned.txt`):

```text
السلام عليكم ورحمة الله وبركاته، اهلا بيكم في قناة تعليم الذكاء الاصطناعي.
```

وكلمات مفتاحية من نفس النص:

```text
الذكاء	3
الاصطناعي	3
```

## الاستخدام كمكتبة / As a library

```python
from arabic_text import normalize, slugify, keywords, stats

normalize("السَّلَامُ عَلَيْكُمْ")        # "السلام عليكم"
slugify("تعلم بايثون")                  # "talm-baythwn"
keywords("الذكاء الاصطناعي في التعليم")  # [('الذكاء', 1), ('الاصطناعي', 1), ...]
stats("نص قصير للتجربة.")["words"]     # 3
```

## الاختبارات / Tests

```bash
python3 -m unittest discover -s tests
```

## ملحوظات / Notes

- الـ slug تقريب صوتي للروابط، مش نقل حرفي أكاديمي.
- تحويل «ة» إلى «ه» اختياري (`--teh-marbuta`) لأنه ممكن يغيّر المعنى.
- Slug output is a practical approximation for URLs, not scholarly transliteration.

## الترخيص / License

MIT — شوف ملف [LICENSE](LICENSE).
