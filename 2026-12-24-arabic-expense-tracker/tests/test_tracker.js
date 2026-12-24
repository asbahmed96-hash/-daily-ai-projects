"use strict";
const assert = require("node:assert");
const { validateEntry, filterByMonth, summarize, categoryTotals, toCSV } = require("../app.js");

// validation
assert.strictEqual(validateEntry({ title: "", amount: 10, date: "2026-12-24" }).ok, false);
assert.strictEqual(validateEntry({ title: "مواصلات", amount: -5, date: "2026-12-24" }).ok, false);
assert.strictEqual(validateEntry({ title: "مواصلات", amount: 10, date: "24/12/2026" }).ok, false);
const good = validateEntry({ title: " مواصلات ", amount: "40.005", type: "expense", category: "مواصلات", date: "2026-12-24" });
assert.strictEqual(good.ok, true);
assert.strictEqual(good.entry.title, "مواصلات");
assert.strictEqual(good.entry.amount, 40.01);
assert.strictEqual(validateEntry({ title: "x", amount: 1, category: "مش موجود", date: "2026-12-24" }).entry.category, "أخرى");

const entries = [
  { id: 1, title: "مرتب شغل حر", amount: 1000, type: "income", category: "شغل ودخل", date: "2026-12-01" },
  { id: 2, title: "مواصلات", amount: 300, type: "expense", category: "مواصلات", date: "2026-12-05" },
  { id: 3, title: "أكل", amount: 100, type: "expense", category: "أكل وشرب", date: "2026-12-06" },
  { id: 4, title: "كورس", amount: 50, type: "expense", category: "مواصلات", date: "2026-11-20" },
];

// month filter + summary
assert.strictEqual(filterByMonth(entries, "2026-12").length, 3);
assert.strictEqual(filterByMonth(entries, "").length, 4);
assert.deepStrictEqual(summarize(filterByMonth(entries, "2026-12")),
  { income: 1000, expense: 400, balance: 600, count: 3 });

// category breakdown (expenses only, biggest first, shares add up)
const cats = categoryTotals(filterByMonth(entries, "2026-12"));
assert.strictEqual(cats[0].category, "مواصلات");
assert.strictEqual(cats[0].share, 75);
assert.strictEqual(cats[1].share, 25);
assert.deepStrictEqual(categoryTotals([]), []);

// CSV export escapes commas/quotes and keeps Arabic
const csv = toCSV([{ title: 'قهوة, "كبيرة"', amount: 60, type: "expense", category: "أكل وشرب", date: "2026-12-24" }]);
assert.ok(csv.includes('"قهوة, ""كبيرة"""'));
assert.ok(csv.startsWith("﻿date,type,category,title,amount"));

console.log("All tests passed ✅");
