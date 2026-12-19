"use strict";

/* ---------- دوال نقية (قابلة للاختبار) / Pure helpers ---------- */

function formatMoney(amount, currency) {
  const value = Math.round(Number(amount) * 100) / 100;
  const text = Number.isInteger(value) ? String(value) : value.toFixed(2);
  return text + " " + currency;
}

function normalizePhone(raw) {
  return String(raw || "").replace(/[^\d]/g, "").replace(/^00/, "");
}

function cartLines(products, cart) {
  const byId = new Map(products.map((p) => [p.id, p]));
  return Object.entries(cart)
    .filter(([id, qty]) => byId.has(id) && qty > 0)
    .map(([id, qty]) => {
      const product = byId.get(id);
      return { product, qty, lineTotal: product.price * qty };
    });
}

function cartSubtotal(lines) {
  return lines.reduce((sum, line) => sum + line.lineTotal, 0);
}

function deliveryFeeFor(subtotal, config) {
  if (subtotal <= 0) return 0;
  if (config.freeDeliveryOver > 0 && subtotal >= config.freeDeliveryOver) return 0;
  return config.deliveryFee || 0;
}

function buildOrderMessage(config, lines, customer) {
  const subtotal = cartSubtotal(lines);
  const fee = deliveryFeeFor(subtotal, config);
  const rows = [
    "طلب جديد من صفحة " + config.shopName,
    "------------------------------"
  ];
  lines.forEach((line, i) => {
    rows.push(
      (i + 1) + ". " + line.product.name +
      " × " + line.qty +
      " = " + formatMoney(line.lineTotal, config.currency)
    );
  });
  rows.push("------------------------------");
  rows.push("الإجمالي الفرعي: " + formatMoney(subtotal, config.currency));
  rows.push("التوصيل: " + (fee === 0 ? "مجاني" : formatMoney(fee, config.currency)));
  rows.push("الإجمالي: " + formatMoney(subtotal + fee, config.currency));
  rows.push("");
  rows.push("الاسم: " + customer.name);
  if (customer.phone) rows.push("الموبايل: " + customer.phone);
  rows.push("العنوان: " + customer.address);
  if (customer.notes) rows.push("ملاحظات: " + customer.notes);
  return rows.join("\n");
}

function buildWhatsAppUrl(config, lines, customer) {
  const phone = normalizePhone(config.whatsappNumber);
  const text = encodeURIComponent(buildOrderMessage(config, lines, customer));
  return "https://wa.me/" + phone + "?text=" + text;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    formatMoney, normalizePhone, cartLines, cartSubtotal,
    deliveryFeeFor, buildOrderMessage, buildWhatsAppUrl
  };
}

/* ---------- واجهة الصفحة / Browser UI ---------- */

if (typeof document !== "undefined") {
  const config = window.SHOP_CONFIG;
  const CART_KEY = "whatsapp-shop-cart";
  let cart = {};
  try { cart = JSON.parse(localStorage.getItem(CART_KEY) || "{}"); } catch (e) { cart = {}; }
  let activeCategory = "الكل";
  let searchText = "";

  const $ = (id) => document.getElementById(id);
  const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));

  function saveCart() { localStorage.setItem(CART_KEY, JSON.stringify(cart)); }

  function setQty(id, qty) {
    if (qty <= 0) delete cart[id]; else cart[id] = Math.min(qty, 99);
    saveCart();
    render();
  }

  function renderCategories() {
    const categories = ["الكل", ...new Set(config.products.map((p) => p.category))];
    $("categories").innerHTML = categories.map((cat) =>
      '<button class="chip' + (cat === activeCategory ? " active" : "") +
      '" data-category="' + escapeHtml(cat) + '">' + escapeHtml(cat) + "</button>"
    ).join("");
    $("categories").querySelectorAll("[data-category]").forEach((btn) => {
      btn.addEventListener("click", () => { activeCategory = btn.dataset.category; render(); });
    });
  }

  function renderProducts() {
    const visible = config.products.filter((p) =>
      (activeCategory === "الكل" || p.category === activeCategory) &&
      (p.name + " " + (p.description || "")).includes(searchText)
    );
    $("products").innerHTML = visible.length ? visible.map((p) => {
      const qty = cart[p.id] || 0;
      return '<article class="card">' +
        '<div class="emoji" aria-hidden="true">' + escapeHtml(p.emoji || "🛒") + "</div>" +
        "<h3>" + escapeHtml(p.name) + "</h3>" +
        '<p class="desc">' + escapeHtml(p.description || "") + "</p>" +
        '<p class="price">' + formatMoney(p.price, config.currency) + "</p>" +
        (qty === 0
          ? '<button class="add" data-add="' + p.id + '">أضف للسلة</button>'
          : '<div class="qty"><button data-dec="' + p.id + '" aria-label="إنقاص">−</button>' +
            "<span>" + qty + "</span>" +
            '<button data-inc="' + p.id + '" aria-label="زيادة">+</button></div>') +
        "</article>";
    }).join("") : '<p class="empty">مفيش منتجات مطابقة لبحثك.</p>';

    $("products").querySelectorAll("[data-add]").forEach((b) =>
      b.addEventListener("click", () => setQty(b.dataset.add, 1)));
    $("products").querySelectorAll("[data-inc]").forEach((b) =>
      b.addEventListener("click", () => setQty(b.dataset.inc, (cart[b.dataset.inc] || 0) + 1)));
    $("products").querySelectorAll("[data-dec]").forEach((b) =>
      b.addEventListener("click", () => setQty(b.dataset.dec, (cart[b.dataset.dec] || 0) - 1)));
  }

  function renderCart() {
    const lines = cartLines(config.products, cart);
    const subtotal = cartSubtotal(lines);
    const fee = deliveryFeeFor(subtotal, config);
    const count = lines.reduce((sum, line) => sum + line.qty, 0);
    $("cart-count").textContent = count;
    $("cart-lines").innerHTML = lines.length ? lines.map((line) =>
      '<div class="cart-line"><span>' + escapeHtml(line.product.name) + " × " + line.qty +
      "</span><strong>" + formatMoney(line.lineTotal, config.currency) + "</strong></div>"
    ).join("") : '<p class="empty">سلتك فاضية لسه.</p>';
    $("subtotal").textContent = formatMoney(subtotal, config.currency);
    $("delivery").textContent = subtotal === 0 ? "—" : (fee === 0 ? "مجاني 🎉" : formatMoney(fee, config.currency));
    $("total").textContent = formatMoney(subtotal + fee, config.currency);
    $("checkout").disabled = lines.length === 0;
  }

  function render() { renderCategories(); renderProducts(); renderCart(); }

  document.addEventListener("DOMContentLoaded", () => {
    document.title = config.shopName + " — اطلب على واتساب";
    $("shop-name").textContent = config.shopName;
    $("tagline").textContent = config.tagline || "";
    $("search").addEventListener("input", (e) => { searchText = e.target.value.trim(); renderProducts(); });
    $("checkout").addEventListener("click", () => {
      const customer = {
        name: $("name").value.trim(),
        phone: $("phone").value.trim(),
        address: $("address").value.trim(),
        notes: $("notes").value.trim()
      };
      const error = $("error");
      if (!customer.name || !customer.address) {
        error.textContent = "من فضلك اكتب الاسم والعنوان عشان نعرف نوصلّك الطلب.";
        error.hidden = false;
        return;
      }
      error.hidden = true;
      window.open(buildWhatsAppUrl(config, cartLines(config.products, cart), customer), "_blank");
    });
    render();
  });
}
