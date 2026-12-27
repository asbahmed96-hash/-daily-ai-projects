# Cafe Menu Builder — منشئ منيو الكافيهات والمطاعم

بيحوّل ملف JSON فيه أصناف المنيو لصفحة HTML واحدة جاهزة: بالعربي (RTL) أو الإنجليزي، بحث فوري، فلترة حسب القسم، علامة «الأكثر طلبًا»، تنبيه للأصناف غير المتاحة، وشكل نضيف للطباعة. الصفحة الناتجة ملف واحد بيشتغل من غير سيرفر ولا مكتبات ولا مفاتيح — ينفع يتبعت للعميل أو يتحط على أي استضافة ثابتة أو يتربط بـ QR على الترابيزة.

Turn a JSON menu into one self-contained HTML page: Arabic (RTL) or English, live search, category filters, "popular" badges, unavailable-item marking, and a clean print layout. The output is a single file — no server, no libraries, no API keys. Send it to a client, host it anywhere static, or link it from a table QR code.

## التشغيل / Usage

```bash
python3 menu_builder.py examples/menu.json -o menu.html
```

افتح `menu.html` في المتصفح. لتعديل المنيو عدّل ملف الـ JSON وشغّل الأمر تاني.

Open `menu.html` in a browser. To change the menu, edit the JSON and run the command again.

## شكل ملف المنيو / Menu format

```json
{
  "name": "كافيه النيل",
  "tagline": "قهوة مختصة وحلويات طازجة",
  "currency": "ج.م",
  "lang": "ar",
  "categories": [
    {"title": "مشروبات ساخنة", "items": [
      {"name": "لاتيه", "description": "إسبريسو مع حليب مبخر", "price": 65.5,
       "popular": true, "tags": ["بدون سكر"], "available": true}
    ]}
  ]
}
```

- `lang`: ‏`ar` أو `en` — بيحدد الاتجاه ونصوص الواجهة.
- `price`: رقم (ممنوع السالب)، وبيتعرض من غير أصفار زيادة: `65.5 ج.م`.
- `popular` و`available` و`tags` و`description` اختيارية.
- الأداة بترفض الأصناف المكررة في نفس القسم والأسعار الناقصة، وبتعمل escape لأي HTML في النصوص.

## الاختبارات / Tests

```bash
python3 -m unittest discover -s tests -v
```

## الترخيص / License

MIT — شوف ملف [LICENSE](LICENSE).
