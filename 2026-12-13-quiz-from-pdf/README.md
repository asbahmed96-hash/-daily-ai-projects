# quiz-from-pdf 📝

**حوّل أي محاضرة PDF إلى كويز جاهز بالذكاء الاصطناعي المجاني** — أسئلة اختياري وصح/غلط ومقالي، مع نموذج الإجابة، في أقل من دقيقة.

Turn any lecture PDF into a ready quiz — multiple-choice, true/false and essay questions with a full answer key — using a free AI provider.

## المميزات / Features

- 📄 يقرأ ملفات PDF أو TXT
- ❓ 3 أنواع أسئلة: اختياري، صح وغلط، مقالي — والعدد تتحكم فيه
- ✅ نموذج إجابة كامل، وإجابة نموذجية للأسئلة المقالية
- 🌍 الكويز بالعربي أو الإنجليزي (`--lang ar`)
- 🆓 بيشتغل بمزودين ذكاء اصطناعي مجانيين: Groq (الافتراضي)، OpenRouter، Pollinations
- 🐍 ملف بايثون واحد، من غير مكتبات تقيلة

## الاستخدام / Usage

1. هات مفتاح Groq مجاني من [console.groq.com](https://console.groq.com) (دقيقتين، من غير كارت).
2. شغّل:

```bash
pip install pypdf          # لقراءة ملفات PDF بس
export GROQ_API_KEY=your_free_key
python3 quiz_from_pdf.py lecture.pdf --questions 15 --lang ar --out quiz.md
```

| الخيار | معناه |
|---|---|
| `--questions N` | عدد الأسئلة الكلي (الافتراضي 15) |
| `--lang ar\|en` | لغة الكويز |
| `--provider groq\|openrouter\|pollinations` | مزود الذكاء الاصطناعي |
| `--out quiz.md` | حفظ الكويز في ملف Markdown |
| `--dry-run` | عرض الـ prompt من غير ما يتصل بالذكاء الاصطناعي |

## مثال / Example

في مجلد [`examples/`](examples/) هتلاقي محاضرة تجريبية والكويز اللي اتولد منها فعليًا:
[`sample_lecture.txt`](examples/sample_lecture.txt) ← [`sample_quiz.md`](examples/sample_quiz.md)

## إزاي بيشتغل / How it works

الأداة بتستخرج نص المحاضرة، وتبنيه في prompt بيطلب من الموديل أسئلة من النص نفسه بس، بأنواع وأعداد محددة، مع نموذج إجابة في الآخر. المفتاح بتاعك بيتحط في متغير بيئة (`GROQ_API_KEY`) ومش بيتحفظ في أي ملف.

## الرخصة / License

[MIT](LICENSE) — استخدمه وعدّل عليه براحتك.
