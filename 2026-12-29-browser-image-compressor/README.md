# 🗜️ ضاغط الصور — Browser Image Compressor

## بالعربي

أداة ويب بسيطة بتصغّر حجم الصور قبل ما تبعتها أو ترفعها على موقع أو منصة جامعة.
كل الضغط بيحصل **في متصفحك** بـ Canvas — الصور ما بتترفعش لأي سيرفر، ومفيش أي مكتبات خارجية.

**المميزات:**
- اسحب وأفلت، أو اختار أكتر من صورة مرة واحدة
- تحكم في الجودة (10–100%) وأقصى عرض بالبكسل (بيحافظ على نسبة الأبعاد ومبيكبّرش الصورة)
- التحويل لـ JPEG أو WebP أو PNG
- معاينة فورية مع الحجم قبل/بعد ونسبة التوفير، وملخص إجمالي لكل الصور
- واجهة عربي RTL، وبتشتغل على الموبايل، ودعم الوضع الليلي

**التشغيل:** افتح `index.html` في أي متصفح حديث — بس كده، مفيش تثبيت.
(أو شغّل سيرفر محلي: `python3 -m http.server` وبعدين افتح `http://localhost:8000`)

**مثال:** صورة موبايل 4000×3000 بحجم 5 MB، بجودة 80% وأقصى عرض 1600،
بتطلع 1600×1200 بحجم أصغر بكتير وجاهزة للرفع.

**الاختبارات:** `node tests/test_compressor.js`

---

## English

A tiny web tool that shrinks images before you send or upload them.
All compression happens **in your browser** via Canvas — images are never
uploaded anywhere, and there are zero external libraries.

**Features:**
- Drag & drop, or pick multiple images at once
- Quality slider (10–100%) and max-width cap (keeps aspect ratio, never upscales)
- Convert to JPEG, WebP, or PNG
- Instant preview with before/after sizes, savings percentage, and a running total
- Arabic RTL interface, mobile-friendly, dark-mode support

**Run it:** open `index.html` in any modern browser — no install needed.
(Or serve locally: `python3 -m http.server`, then open `http://localhost:8000`)

**Example:** a 4000×3000, 5 MB phone photo at 80% quality and 1600px max width
comes out at 1600×1200 and a fraction of the size, ready to upload.

**Tests:** `node tests/test_compressor.js`

## License

MIT
