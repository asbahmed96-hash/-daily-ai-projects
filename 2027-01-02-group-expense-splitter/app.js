"use strict";
/* Group Expense Splitter — pure logic (testable in Node) + browser UI.
   All money is handled in integer cents to avoid float rounding errors. */

function toCents(value) {
  const n = Number(String(value).replace(/[٠-٩]/g, (d) => "٠١٢٣٤٥٦٧٨٩".indexOf(d)).replace(",", "."));
  if (!Number.isFinite(n) || n < 0) throw new Error("invalid amount");
  return Math.round(n * 100);
}
function formatMoney(cents, currency) {
  const sign = cents < 0 ? "-" : "";
  const abs = Math.abs(cents);
  return sign + (abs / 100).toFixed(2).replace(/\.00$/, "") + (currency ? " " + currency : "");
}

/* people: ["Ahmed", ...]
   expenses: [{title, payer, amountCents, participants:[names]}]
   Returns {name: balanceCents} — positive = should receive, negative = owes. */
function computeBalances(people, expenses) {
  const balances = {};
  people.forEach((p) => { balances[p] = 0; });
  for (const e of expenses) {
    if (!(e.payer in balances)) throw new Error("unknown payer: " + e.payer);
    if (!e.participants || e.participants.length === 0) throw new Error("expense needs participants");
    if (!Number.isInteger(e.amountCents) || e.amountCents <= 0) throw new Error("amount must be positive");
    balances[e.payer] += e.amountCents;
    const base = Math.floor(e.amountCents / e.participants.length);
    let remainder = e.amountCents - base * e.participants.length;
    for (const p of e.participants) {
      if (!(p in balances)) throw new Error("unknown participant: " + p);
      balances[p] -= base + (remainder > 0 ? 1 : 0);
      if (remainder > 0) remainder -= 1;
    }
  }
  return balances;
}

/* Greedy settlement: fewest practical transfers, largest amounts first. */
function settle(balances) {
  const debtors = [], creditors = [];
  for (const [name, cents] of Object.entries(balances)) {
    if (cents < 0) debtors.push({ name, cents: -cents });
    else if (cents > 0) creditors.push({ name, cents });
  }
  debtors.sort((a, b) => b.cents - a.cents);
  creditors.sort((a, b) => b.cents - a.cents);
  const transfers = [];
  let i = 0, j = 0;
  while (i < debtors.length && j < creditors.length) {
    const pay = Math.min(debtors[i].cents, creditors[j].cents);
    if (pay > 0) transfers.push({ from: debtors[i].name, to: creditors[j].name, amountCents: pay });
    debtors[i].cents -= pay; creditors[j].cents -= pay;
    if (debtors[i].cents === 0) i += 1;
    if (creditors[j].cents === 0) j += 1;
  }
  return transfers;
}

function summaryText(people, expenses, currency) {
  const balances = computeBalances(people, expenses);
  const transfers = settle(balances);
  const total = expenses.reduce((s, e) => s + e.amountCents, 0);
  const lines = ["🧾 تقسيم المصروفات", "الإجمالي: " + formatMoney(total, currency), ""];
  if (transfers.length === 0) lines.push("كله متساوي، مفيش حد عليه حاجة ✅");
  else transfers.forEach((t) => lines.push(t.from + " ← يدفع لـ " + t.to + ": " + formatMoney(t.amountCents, currency)));
  return lines.join("\n");
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { toCents, formatMoney, computeBalances, settle, summaryText };
}

/* ---------------- Browser UI ---------------- */
if (typeof document !== "undefined") {
  const KEY = "group-expense-splitter-v1";
  let state = { people: [], expenses: [], currency: "جنيه" };
  try { const saved = JSON.parse(localStorage.getItem(KEY)); if (saved && saved.people) state = saved; } catch (e) { /* fresh start */ }
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* storage unavailable */ } }

  function render() {
    $("currency").value = state.currency;
    $("people").innerHTML = state.people.map((p, i) =>
      '<span class="chip">' + esc(p) + ' <button data-del-person="' + i + '" title="حذف">×</button></span>').join("") || '<p class="muted">لسه مفيش أسماء. ضيف أول اسم فوق.</p>';
    $("payer").innerHTML = state.people.map((p) => "<option>" + esc(p) + "</option>").join("");
    $("participants").innerHTML = state.people.map((p) =>
      '<label class="check"><input type="checkbox" value="' + esc(p) + '" checked> ' + esc(p) + "</label>").join("");
    $("expenses").innerHTML = state.expenses.map((e, i) =>
      "<li><b>" + esc(e.title) + "</b> — " + formatMoney(e.amountCents, state.currency) +
      " دفعها " + esc(e.payer) + " على " + e.participants.map(esc).join("، ") +
      ' <button data-del-expense="' + i + '">حذف</button></li>').join("") || '<li class="muted">مفيش مصروفات لسه.</li>';

    let html = "";
    if (state.people.length && state.expenses.length) {
      const balances = computeBalances(state.people, state.expenses);
      const transfers = settle(balances);
      html = "<h3>مين عليه لمين؟</h3>" + (transfers.length
        ? "<ul>" + transfers.map((t) => "<li><b>" + esc(t.from) + "</b> يدفع لـ <b>" + esc(t.to) + "</b>: " + formatMoney(t.amountCents, state.currency) + "</li>").join("") + "</ul>"
        : '<p>كله متساوي ✅</p>');
      html += '<p class="muted">الإجمالي: ' + formatMoney(state.expenses.reduce((s, e) => s + e.amountCents, 0), state.currency) + "</p>";
    }
    $("result").innerHTML = html;
    save();
  }

  document.addEventListener("DOMContentLoaded", () => {
    $("add-person").onclick = () => {
      const name = $("person-name").value.trim();
      if (!name) return;
      if (state.people.includes(name)) { alert("الاسم موجود أصلًا"); return; }
      state.people.push(name); $("person-name").value = ""; render();
    };
    $("add-expense").onclick = () => {
      const title = $("title").value.trim() || "مصروف";
      const participants = [...document.querySelectorAll("#participants input:checked")].map((c) => c.value);
      let amountCents;
      try { amountCents = toCents($("amount").value); } catch (e) { alert("اكتب مبلغ صح"); return; }
      if (!state.people.length || !participants.length || amountCents <= 0) { alert("ضيف أسماء ومبلغ واختر المشاركين"); return; }
      state.expenses.push({ title, payer: $("payer").value, amountCents, participants });
      $("title").value = ""; $("amount").value = ""; render();
    };
    $("demo").onclick = () => {
      state = { currency: "جنيه", people: ["أحمد", "سارة", "عمر"], expenses: [
        { title: "أكل", payer: "أحمد", amountCents: 30000, participants: ["أحمد", "سارة", "عمر"] },
        { title: "مواصلات", payer: "سارة", amountCents: 9000, participants: ["أحمد", "سارة", "عمر"] },
      ] };
      render();
    };
    $("clear").onclick = () => { if (confirm("تمسح كل حاجة؟")) { state = { people: [], expenses: [], currency: state.currency }; render(); } };
    $("copy").onclick = async () => {
      if (!state.expenses.length) { alert("مفيش حاجة تتنسخ لسه"); return; }
      const text = summaryText(state.people, state.expenses, state.currency);
      try { await navigator.clipboard.writeText(text); $("copy").textContent = "اتنسخ ✅"; }
      catch (e) { prompt("انسخ الملخص:", text); }
      setTimeout(() => { $("copy").textContent = "نسخ ملخص للواتساب"; }, 2000);
    };
    $("currency").onchange = () => { state.currency = $("currency").value.trim() || "جنيه"; render(); };
    document.body.addEventListener("click", (ev) => {
      const dp = ev.target.dataset && ev.target.dataset.delPerson;
      const de = ev.target.dataset && ev.target.dataset.delExpense;
      if (dp !== undefined) {
        const name = state.people[Number(dp)];
        if (state.expenses.some((e) => e.payer === name || e.participants.includes(name))) { alert("الاسم ده في مصروفات، احذف المصروفات الأول"); return; }
        state.people.splice(Number(dp), 1); render();
      }
      if (de !== undefined) { state.expenses.splice(Number(de), 1); render(); }
    });
    render();
  });
}
