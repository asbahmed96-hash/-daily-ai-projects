# Link-in-Bio Builder — منشئ صفحة روابط

بيحوّل ملف JSON صغير لصفحة روابط واحدة (Link in Bio) جاهزة للنشر:
اسم وصورة ووصف وروابطك كلها في صفحة واحدة تحط لينكها في بايو إنستغرام
أو تيك توك أو واتساب. الصفحة ملف HTML واحد بيشتغل من غير سيرفر ومن غير
أي مكتبات — ارفعها على أي استضافة ثابتة مجانية (GitHub Pages مثلًا).

Turn a small JSON profile into one standalone link-in-bio HTML page —
no server, no dependencies, Python standard library only. Upload the
generated file to any static host (e.g. GitHub Pages).

## المميزات / Features

- عربي RTL وإنجليزي LTR من نفس الأداة
- ٤ ثيمات ألوان: `midnight` و`sand` و`forest` و`rose`
- رابط «مميز» بلون مختلف (زرار الطلب مثلًا) بـ `"featured": true`
- زرار مشاركة بيستخدم مشاركة الموبايل، ولو مش متاحة بينسخ الرابط
- تحقق من الروابط: بيقبل `http` و`https` و`mailto` و`tel` بس،
  ويرفض أي حاجة خطرة زي `javascript:`
- من غير صورة؟ بيحط أول حروف من الاسم مكانها تلقائيًا
- كل النصوص بتتفلتر (HTML escaping) فمفيش حقن أكواد في الصفحة

## التشغيل / Usage

محتاج بايثون ٣ بس، من غير تثبيت أي حاجة.

```bash
# ١) اعمل ملف بداية وعدّله ببياناتك
python3 link_in_bio.py --init profile.json

# ٢) ابنِ الصفحة
python3 link_in_bio.py profile.json -o index.html

# أو جرّب المثال الجاهز
python3 link_in_bio.py examples/profile.json -o examples/demo.html

# غيّر الثيم من غير ما تعدّل الملف
python3 link_in_bio.py profile.json --theme forest
```

## شكل ملف البروفايل / Profile format

```json
{
  "name": "مطبخ نور — أكل بيتي",
  "bio": "أكل بيتي طازة كل يوم، توصيل لحد الباب",
  "lang": "ar",
  "theme": "sand",
  "avatar_url": "",
  "links": [
    {"title": "اطلب على واتساب", "url": "https://wa.me/201000000000",
     "subtitle": "من 10 الصبح لـ 10 بالليل", "featured": true},
    {"title": "إنستغرام", "url": "https://instagram.com/example"}
  ]
}
```

| الحقل | مطلوب؟ | ملحوظة |
|---|---|---|
| `name` | أيوه | الاسم اللي بيظهر فوق |
| `bio` | لا | سطر تعريفي |
| `lang` | لا | `ar` (افتراضي) أو `en` |
| `theme` | لا | `midnight` (افتراضي) أو `sand` أو `forest` أو `rose` |
| `avatar_url` | لا | لينك صورة http/https، أو سيبه فاضي لحروف الاسم |
| `links[].title` / `links[].url` | أيوه | عنوان الرابط وعنوانه |
| `links[].subtitle` | لا | سطر صغير تحت العنوان |
| `links[].featured` | لا | `true` عشان الرابط يتلوّن بلون الثيم |

## فكرة خدمة / Sell it as a service

دي صفحة بيحتاجها أي محل صغير أو صانع محتوى أو فريلانسر. اعملها للعميل
ببياناته وروابطه، وارفعهاله على استضافة ثابتة، واديله اللينك يحطه في
البايو — خدمة صغيرة وسريعة تقدر تعرضها على محلات وصناع محتوى حواليك.

## الاختبارات / Tests

```bash
python3 -m unittest discover tests
```

## الترخيص / License

MIT — شوف ملف [LICENSE](LICENSE).
