"use strict";
/* Arabic Expense Tracker — pure logic + browser UI. No libraries, no server.
   Data lives only in the visitor's browser (localStorage). */

const CATEGORIES = ["أكل وشرب", "مواصلات", "مذاكرة وكورسات", "فواتير", "ترفيه", "شغل ودخل", "أخرى"];

function round2(n) { return Math.round((Number(n) + Number.EPSILON) * 100) / 100; }

function validateEntry(raw) {
  const title = String((raw && raw.title) || "").trim();
  const amount = Number(raw && raw.amount);
  const type = raw && raw.type === "income" ? "income" : "expense";
  const category = CATEGORIES.includes(raw && raw.category) ? raw.category : "أخرى";
  const date = String((raw && raw.date) || "").trim();
  if (!title) return { ok: false, error: "اكتب وصف العملية" };
  if (!Number.isFinite(amount) || amount <= 0) return { ok: false, error: "المبلغ لازم يكون رقم أكبر من صفر" };
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return { ok: false, error: "اختار تاريخ صحيح" };
  return { ok: true, entry: { title, amount: round2(amount), type, category, date } };
}

/* month: "YYYY-MM" or "" for all entries */
function filterByMonth(entries, month) {
  if (!month) return entries.slice();
  return entries.filter((e) => e.date.startsWith(month));
}

function summarize(entries) {
  let income = 0, expense = 0;
  for (const e of entries) {
    if (e.type === "income") income += e.amount; else expense += e.amount;
  }
  income = round2(income); expense = round2(expense);
  return { income, expense, balance: round2(income - expense), count: entries.length };
}

/* Expense totals per category, biggest first, with share of total spending. */
function categoryTotals(entries) {
  const totals = new Map();
  let total = 0;
  for (const e of entries) {
    if (e.type !== "expense") continue;
    totals.set(e.category, round2((totals.get(e.category) || 0) + e.amount));
    total += e.amount;
  }
  total = round2(total);
  return [...totals.entries()]
    .map(([category, amount]) => ({ category, amount, share: total ? round2((amount / total) * 100) : 0 }))
    .sort((a, b) => b.amount - a.amount);
}

function csvCell(value) {
  const s = String(value == null ? "" : value);
  return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

function toCSV(entries) {
  const rows = [["date", "type", "category", "title", "amount"]];
  for (const e of entries) rows.push([e.date, e.type, e.category, e.title, e.amount]);
  // BOM so Excel opens Arabic text correctly.
  return "﻿" + rows.map((r) => r.map(csvCell).join(",")).join("\n") + "\n";
}

function formatMoney(amount, currency) {
  const formatted = Number(amount).toLocaleString("ar-EG", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return formatted + " " + (currency || "ج.م");
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { CATEGORIES, validateEntry, filterByMonth, summarize, categoryTotals, toCSV, formatMoney, round2 };
}

/* ---------------- Browser UI ---------------- */
if (typeof document !== "undefined") {
  const KEY = "arabic-expense-tracker-v1";
  const $ = (id) => document.getElementById(id);
  let entries = [];
  try { entries = JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (_) { entries = []; }
  if (!Array.isArray(entries)) entries = [];

  const today = new Date().toISOString().slice(0, 10);
  $("date").value = today;
  $("month").value = today.slice(0, 7);
  $("category").innerHTML = CATEGORIES.map((c) => `<option>${c}</option>`).join("");

  function save() { localStorage.setItem(KEY, JSON.stringify(entries)); }
  function esc(s) { return String(s).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch])); }

  function render() {
    const month = $("month").value;
    const visible = filterByMonth(entries, month)
      .slice().sort((a, b) => b.date.localeCompare(a.date) || b.id - a.id);
    const sum = summarize(visible);
    $("income").textContent = formatMoney(sum.income);
    $("expense").textContent = formatMoney(sum.expense);
    $("balance").textContent = formatMoney(sum.balance);
    $("balance").className = sum.balance < 0 ? "neg" : "pos";

    const cats = categoryTotals(visible);
    $("categories").innerHTML = cats.length
      ? cats.map((c) => `<div class="cat"><span>${esc(c.category)}</span>
          <div class="bar"><i style="width:${c.share}%"></i></div>
          <b>${formatMoney(c.amount)} (${c.share}٪)</b></div>`).join("")
      : "<p class='muted'>مفيش مصروفات في الفترة دي لسه.</p>";

    $("list").innerHTML = visible.length
      ? visible.map((e) => `<li>
          <span class="badge ${e.type}">${e.type === "income" ? "دخل" : "مصروف"}</span>
          <span class="grow"><b>${esc(e.title)}</b><small>${esc(e.category)} — ${esc(e.date)}</small></span>
          <b class="${e.type === "income" ? "pos" : "neg"}">${e.type === "income" ? "+" : "−"}${formatMoney(e.amount)}</b>
          <button type="button" data-del="${e.id}" aria-label="حذف">✕</button>
        </li>`).join("")
      : "<li class='muted'>مفيش عمليات هنا. ضيف أول عملية من فوق 👆</li>";
  }

  $("add").addEventListener("click", () => {
    const result = validateEntry({
      title: $("title").value, amount: $("amount").value,
      type: $("type").value, category: $("category").value, date: $("date").value,
    });
    if (!result.ok) { $("error").textContent = result.error; return; }
    $("error").textContent = "";
    entries.push({ id: Date.now(), ...result.entry });
    save(); render();
    $("title").value = ""; $("amount").value = ""; $("title").focus();
  });

  $("list").addEventListener("click", (event) => {
    const id = event.target.dataset && event.target.dataset.del;
    if (!id) return;
    entries = entries.filter((e) => String(e.id) !== id);
    save(); render();
  });

  $("month").addEventListener("change", render);
  $("all").addEventListener("click", () => { $("month").value = ""; render(); });

  $("export").addEventListener("click", () => {
    const visible = filterByMonth(entries, $("month").value);
    const blob = new Blob([toCSV(visible)], { type: "text/csv;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "expenses.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  render();
}
