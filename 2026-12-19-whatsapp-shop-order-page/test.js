"use strict";
// اختبارات سريعة: node test.js
const assert = require("assert");
const {
  formatMoney, normalizePhone, cartLines, cartSubtotal,
  deliveryFeeFor, buildOrderMessage, buildWhatsAppUrl
} = require("./app.js");

const config = {
  shopName: "محل تجريبي", whatsappNumber: "+20 100-000-0000",
  currency: "ج.م", deliveryFee: 30, freeDeliveryOver: 500
};
const products = [
  { id: "a", name: "عسل", price: 180 },
  { id: "b", name: "قهوة", price: 130 }
];

assert.strictEqual(formatMoney(180, "ج.م"), "180 ج.م");
assert.strictEqual(formatMoney(12.5, "ج.م"), "12.50 ج.م");
assert.strictEqual(normalizePhone("+20 100-000-0000"), "201000000000");
assert.strictEqual(normalizePhone("00201000000000"), "201000000000");

// سلة فيها منتج معروف وكمية صفر ومنتج مش موجود
const lines = cartLines(products, { a: 2, b: 0, ghost: 5 });
assert.strictEqual(lines.length, 1);
assert.strictEqual(cartSubtotal(lines), 360);
assert.strictEqual(deliveryFeeFor(360, config), 30);
assert.strictEqual(deliveryFeeFor(500, config), 0); // توصيل مجاني عند الحد
assert.strictEqual(deliveryFeeFor(0, config), 0);

const customer = { name: "أحمد", phone: "01000000000", address: "المنوفية", notes: "" };
const message = buildOrderMessage(config, lines, customer);
assert.ok(message.includes("عسل × 2 = 360 ج.م"));
assert.ok(message.includes("الإجمالي: 390 ج.م"));
assert.ok(message.includes("الاسم: أحمد"));
assert.ok(!message.includes("ملاحظات"));

const url = buildWhatsAppUrl(config, lines, customer);
assert.ok(url.startsWith("https://wa.me/201000000000?text="));
assert.strictEqual(decodeURIComponent(url.split("?text=")[1]), message);

console.log("✅ كل الاختبارات عدّت (10 تأكيدات)");
