# مقسّم المصروفات الجماعية 🧾

## بالعربي

صفحة ويب واحدة بالعربي (RTL) بتقسّم مصروفات أي مجموعة — رحلة، سكن مشترك، أكل مع الصحاب — وبتقولك **مين يدفع لمين وكام** بأقل عدد تحويلات ممكن، بدل عشرين تحويلة صغيرة.

### المميزات
- ضيف الأسماء، وبعدين كل مصروف: إيه هو، كام، مين دفع، والمصروف ده على مين (مش لازم الكل).
- الحساب بالقرش (أعداد صحيحة) فمفيش أخطاء تقريب، والباقي بيتوزع قرش قرش.
- أرقام عربية (١٢٣) مقبولة في المبلغ، والعملة قابلة للتغيير.
- زرار **نسخ ملخص للواتساب** بيجهز رسالة جاهزة للجروب.
- البيانات محفوظة في متصفحك بس (`localStorage`) — من غير سيرفر ولا حساب ولا مكتبات.

### التشغيل
افتح `index.html` في المتصفح. بس كده. أو جرّب زرار «مثال جاهز».

### مثال
أحمد دفع 300 أكل على التلاتة، وسارة دفعت 90 مواصلات على التلاتة:

```
🧾 تقسيم المصروفات
الإجمالي: 390 جنيه

عمر ← يدفع لـ أحمد: 130 جنيه
سارة ← يدفع لـ أحمد: 40 جنيه
```

### الاختبارات
```bash
node tests/test_splitter.js
```

---

## English

A single Arabic-first (RTL) web page that splits group expenses — a trip, shared flat, or dinner with friends — and tells you **who pays whom, and how much**, with as few transfers as possible.

### Features
- Add people, then each expense: what, how much, who paid, and who it covers (not everyone has to share every expense).
- Money is handled in integer cents, so no float rounding errors; remainder cents are distributed one by one.
- Arabic-Indic digits (١٢٣) are accepted in amounts; the currency label is editable.
- **Copy WhatsApp summary** prepares a ready-to-paste message for the group chat.
- Data stays in your browser (`localStorage`) — no server, no account, no libraries.

### Run
Open `index.html` in your browser, or hit the built-in demo button.

### Tests
```bash
node tests/test_splitter.js
```

## License
MIT — see [LICENSE](LICENSE).
