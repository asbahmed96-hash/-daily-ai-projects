# متتبّع المصروفات — Arabic Expense Tracker 💰

صفحة ويب واحدة بالعربي (RTL) لتسجيل الدخل والمصروفات ومعرفة فلوسك رايحة فين — من غير سيرفر، من غير حساب، ومن غير أي مكتبات. البيانات بتتخزن في متصفح الزائر بس (`localStorage`) ومش بتطلع بره جهازه.

A single Arabic (RTL) web page to track income and expenses and see where the money goes — no server, no account, no libraries. Data stays in the visitor's browser (`localStorage`) and never leaves the device.

## بيعمل إيه؟ / Features

- ➕ إضافة دخل أو مصروف: وصف، مبلغ، تصنيف (أكل، مواصلات، مذاكرة، فواتير…)، وتاريخ — مع التحقق من البيانات قبل الحفظ
- 📊 ملخص فوري: إجمالي الدخل، المصروفات، والرصيد
- 🍰 توزيع المصروفات حسب التصنيف بأشرطة ونسب مئوية
- 🗓️ فلترة حسب الشهر أو عرض كل الشهور
- ⬇️ تصدير CSV يفتح في Excel بالعربي صح (مع BOM)
- 🗑️ حذف أي عملية، وكل حاجة بتتحفظ تلقائيًا في المتصفح

- Add income/expense entries with validation (title, amount, category, date)
- Live summary: total income, expenses, and balance
- Per-category spending breakdown with bars and percentages
- Filter by month, export to CSV (Excel-friendly Arabic), delete entries
- Everything persists automatically in `localStorage`

## التشغيل / How to run

افتح `index.html` في أي متصفح — بس كده. أو ارفع الفولدر على أي استضافة ثابتة (GitHub Pages مثلًا) وشارك اللينك.

Open `index.html` in any browser — that's it. Or deploy the folder to any static host (e.g. GitHub Pages) and share the link.

## مثال / Example

1. النوع: **دخل** — الوصف: «شغل حر» — المبلغ: 1000 — التصنيف: شغل ودخل
2. النوع: **مصروف** — الوصف: «مواصلات الجامعة» — المبلغ: 300 — التصنيف: مواصلات
3. النوع: **مصروف** — الوصف: «أكل» — المبلغ: 100 — التصنيف: أكل وشرب

النتيجة: دخل 1000، مصروفات 400، رصيد 600 — والمواصلات واخدة 75٪ من مصروفاتك.

Result: income 1000, expenses 400, balance 600 — transport is 75% of your spending.

## الاختبارات / Tests

```bash
node tests/test_tracker.js
```

الاختبارات بتغطي التحقق من البيانات، فلترة الشهور، الملخص، توزيع التصنيفات، وتصدير CSV.
Tests cover validation, month filtering, summaries, category breakdown, and CSV export.

## البنية / Structure

| الملف | دوره |
|---|---|
| `index.html` | الصفحة (عربي RTL) |
| `style.css` | التنسيق |
| `app.js` | منطق الحسابات + واجهة المتصفح |
| `tests/test_tracker.js` | اختبارات Node للمنطق |

## الترخيص / License

MIT — استخدمه وعدّله براحتك.
