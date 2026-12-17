# ⏱️ مؤقّت التركيز — Pomodoro Focus Timer

مؤقّت بومودورو بالعربي (RTL) شغال في المتصفح على طول، من غير أي مكتبات أو تثبيت — افتح `index.html` وابدأ تركيز.

An Arabic-first (RTL) Pomodoro timer that runs in the browser with zero dependencies — just open `index.html`.

## بيعمل إيه؟ / Features

- 🍅 جلسات تركيز واستراحة قصيرة وطويلة (الافتراضي 25 / 5 / 15 دقيقة، وتقدر تغيّرها)
- 🔁 بعد كل ٤ جلسات تركيز بيقترح استراحة طويلة تلقائيًا
- 🎯 خانة «هتركز على إيه دلوقتي؟» وعدّاد جلسات النهاردة — بيتحفظوا في متصفحك (localStorage)
- 🔊 تنبيه صوتي لما الجلسة تخلص، والوقت بيظهر في عنوان التبويب
- ⌨️ مسافة (Space) للبدء والإيقاف المؤقت، وزر تخطّي ومن الأول
- 📱 شغال على الموبايل والكمبيوتر، ومن غير إنترنت بعد ما يتحمّل

- Focus / short-break / long-break sessions (25 / 5 / 15 min by default, adjustable)
- A long break is suggested automatically after every 4 focus sessions
- "What are you focusing on?" task field + today's session counter, saved in localStorage
- Sound alert on finish, remaining time in the tab title, Space to start/pause

## إزاي تشغّله / How to run

افتح `index.html` في أي متصفح. أو شغّل سيرفر محلي:

Open `index.html` in any browser, or serve it locally:

```bash
python3 -m http.server 8000
# then visit http://localhost:8000
```

## مثال / Example

1. اكتب مهمتك: «مذاكرة محاضرة البايثون».
2. دوس «ابدأ» وركّز ٢٥ دقيقة.
3. لما يرن، خد استراحة ٥ دقايق — وبعد ٤ جلسات استراحة طويلة ١٥ دقيقة.

## الاختبارات / Tests

منطق المؤقّت (تنسيق الوقت، حساب التقدم، ترتيب الجلسات) متغطي باختبارات Node:

```bash
node tests/test_timer.js
```

## الملفات / Files

| الملف | وظيفته |
|---|---|
| `index.html` | الصفحة |
| `style.css` | الشكل والألوان |
| `app.js` | منطق المؤقّت |
| `tests/test_timer.js` | اختبارات المنطق |

## الرخصة / License

MIT — شوف ملف [LICENSE](LICENSE).
