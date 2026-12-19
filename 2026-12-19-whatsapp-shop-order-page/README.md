# صفحة طلبات واتساب للمحلات الصغيرة 🛒💬

صفحة ويب بسيطة بالعربي (RTL) لأي محل صغير: العميل يختار المنتجات، يضيفها للسلة،
ويدوس زرار واحد — فتفتح واتساب برسالة جاهزة فيها الطلب كامل بالأسعار والإجمالي
واسم العميل وعنوانه. من غير سيرفر، ومن غير تسجيل، ومن غير دفع أونلاين.

## المميزات

- بحث فوري وفلترة حسب القسم
- سلة بتتحفظ في متصفح العميل (localStorage) حتى لو قفل الصفحة ورجع
- حساب تلقائي: إجمالي فرعي + رسوم توصيل + توصيل مجاني فوق مبلغ معيّن
- رسالة واتساب منظمة جاهزة للإرسال عبر رابط `wa.me`
- تخصيص كامل من ملف واحد بس: `config.js`
- من غير أي مكتبات — HTML وCSS وJavaScript بس

## التشغيل

افتح `index.html` في المتصفح على طول، أو ارفع الملفات على أي استضافة ثابتة
(GitHub Pages مثلًا) وشارك اللينك مع عملائك.

## التخصيص

عدّل `config.js` بس:

```js
window.SHOP_CONFIG = {
  shopName: "اسم محلك",
  whatsappNumber: "2010xxxxxxxx", // رقمك بصيغة دولية من غير +
  currency: "ج.م",
  deliveryFee: 30,
  freeDeliveryOver: 500,          // التوصيل مجاني من المبلغ ده
  products: [
    { id: "p1", name: "اسم المنتج", category: "القسم", price: 100,
      emoji: "🍯", description: "وصف قصير" }
  ]
};
```

## الاختبار

```bash
node test.js
```

بيختبر حساب السلة ورسوم التوصيل وبناء رسالة الطلب ولينك واتساب.

## مثال على رسالة الطلب

```text
طلب جديد من صفحة محل النور
------------------------------
1. عسل نحل طبيعي 500 جم × 2 = 360 ج.م
------------------------------
الإجمالي الفرعي: 360 ج.م
التوصيل: 30 ج.م
الإجمالي: 390 ج.م

الاسم: أحمد
العنوان: المنوفية، الشهداء
```

---

# WhatsApp Shop Order Page 🛒💬

A simple Arabic (RTL) web page for small shops: customers pick products,
add them to a cart, and tap one button — WhatsApp opens with a ready-made
message containing the full order, prices, total, name, and address.
No server, no sign-up, no online payment.

## Features

- Instant search and category filtering
- Cart persisted in the customer's browser (localStorage)
- Automatic totals: subtotal + delivery fee + free delivery over a threshold
- Formatted WhatsApp order message via a `wa.me` link
- Fully customized from a single file: `config.js`
- Zero dependencies — plain HTML, CSS, and JavaScript

## Run it

Open `index.html` in a browser, or deploy the files to any static host
(e.g. GitHub Pages) and share the link with your customers.

## Customize

Edit only `config.js`: shop name, WhatsApp number (international format,
no `+`), currency, delivery fee, free-delivery threshold, and your products.

## Test

```bash
node test.js
```

Covers cart math, delivery fees, order-message building, and the WhatsApp link.

## License

MIT — see [LICENSE](LICENSE).
