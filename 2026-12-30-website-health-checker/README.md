# فاحص صحة المواقع / Website Health Checker 🩺

أداة بايثون صغيرة بتفحص مواقعك وتقولك: الموقع شغال ولا واقع، بيرد في قد إيه،
وشهادة الـ SSL فاضل عليها كام يوم قبل ما تخلص — عشان ما تتفاجئش إن موقع عميل
وقع أو شهادته انتهت. من غير أي مكتبات خارجية ولا مفاتيح API.

A small Python tool that checks your websites and reports: up or down,
response time, and how many days are left on the TLS certificate — so a
client site never surprises you by going down or letting its certificate
expire. No dependencies, no API keys.

## بيعمل إيه / Features

- ✅ فحص حالة كل موقع (كود HTTP) مع إعادة محاولة عند فشل الاتصال
- 🐢 تنبيه لو الرد بطيء (الحد قابل للتعديل)
- 🔒 أيام شهادة SSL المتبقية، وتحذير لو أقل من 30 يوم
- ↪️ متابعة التحويلات (redirects) وعرض الرابط النهائي
- 📄 تقارير Markdown وJSON جاهزة تبعتها لعميل
- 🔢 كود خروج `1` لو فيه موقع واقع — ينفع في cron أو CI

- HTTP status check with retries on connection failure
- Slow-response flag (configurable threshold)
- TLS certificate days left, with a warning under 30 days
- Follows redirects and shows the final URL
- Markdown + JSON reports you can send to a client
- Exit code `1` when a site is down — cron/CI friendly

## التشغيل / Usage

محتاج بايثون 3.10 أو أحدث بس. / Python 3.10+ only.

```bash
# موقع واحد / one site
python3 website_health.py https://example.com

# قائمة مواقع من ملف + تقارير / a list from a file, with reports
python3 website_health.py --file examples/sites.txt --markdown report.md --json report.json
```

ملف المواقع: رابط في كل سطر، أو `الاسم | الرابط`، والسطور اللي بتبدأ بـ `#` تعليقات.
The sites file: one URL per line, or `Name | URL`; `#` lines are comments.

```
متجري | https://shop.example.com
https://example.org
```

### خيارات / Options

| الخيار | معناه |
|---|---|
| `--timeout 10` | أقصى وقت انتظار لكل موقع بالثواني |
| `--retries 1` | محاولات إضافية عند فشل الاتصال |
| `--slow-ms 2000` | الرد الأبطأ من كده يعتبر بطيء |
| `--no-tls` | تخطي فحص شهادة SSL |
| `--markdown FILE` / `--json FILE` | حفظ التقرير |

## مثال للنتيجة / Example output

```
✅ شغال / UP  موقعي  [200]  184ms — SSL فاضل 64 يوم
❌ واقع / DOWN  مدونة العميل  [503]  912ms
1/2 شغال / up
```

## الاختبارات / Tests

```bash
python3 -m unittest discover tests
```

الاختبارات بتشتغل على سيرفر محلي، مش محتاجة إنترنت.
Tests run against a local server — no internet needed.

## ملحوظة / Note

افحص بس المواقع اللي بتاعتك أو بتديرها بإذن صاحبها.
Only check websites you own or manage with the owner's permission.

## الترخيص / License

MIT
