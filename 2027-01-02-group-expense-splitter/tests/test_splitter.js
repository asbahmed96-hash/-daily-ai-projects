"use strict";
const assert = require("assert");
const { toCents, formatMoney, computeBalances, settle, summaryText } = require("../app.js");

// money parsing, incl. Arabic-Indic digits
assert.strictEqual(toCents("12.50"), 1250);
assert.strictEqual(toCents("١٢٫٥".replace("٫", ".")), 1250);
assert.strictEqual(formatMoney(1250, "جنيه"), "12.50 جنيه");
assert.strictEqual(formatMoney(1200), "12");

// demo scenario: Ahmed paid 300 for 3, Sara paid 90 for 3
const people = ["أحمد", "سارة", "عمر"];
const expenses = [
  { title: "أكل", payer: "أحمد", amountCents: 30000, participants: people },
  { title: "مواصلات", payer: "سارة", amountCents: 9000, participants: people },
];
const balances = computeBalances(people, expenses);
assert.deepStrictEqual(balances, { "أحمد": 17000, "سارة": -4000, "عمر": -13000 });
assert.strictEqual(Object.values(balances).reduce((a, b) => a + b, 0), 0, "balances sum to zero");

const transfers = settle(balances);
assert.deepStrictEqual(transfers, [
  { from: "عمر", to: "أحمد", amountCents: 13000 },
  { from: "سارة", to: "أحمد", amountCents: 4000 },
]);

// uneven split: 100.00 over 3 people — remainder cents distributed, nothing lost
const odd = computeBalances(people, [{ title: "x", payer: "أحمد", amountCents: 10000, participants: people }]);
assert.strictEqual(Object.values(odd).reduce((a, b) => a + b, 0), 0);
assert.strictEqual(odd["أحمد"], 6666); // 10000 - 3334
assert.strictEqual(odd["سارة"], -3333);
assert.strictEqual(odd["عمر"], -3333);

// subset participants: only two share an expense
const sub = computeBalances(people, [{ title: "قهوة", payer: "عمر", amountCents: 6000, participants: ["عمر", "سارة"] }]);
assert.deepStrictEqual(sub, { "أحمد": 0, "سارة": -3000, "عمر": 3000 });

// already settled
assert.deepStrictEqual(settle({ a: 0, b: 0 }), []);
assert.ok(summaryText(people, expenses, "جنيه").includes("عمر ← يدفع لـ أحمد: 130 جنيه"));

// invalid input is rejected, not silently swallowed
assert.throws(() => computeBalances(people, [{ title: "x", payer: "غريب", amountCents: 100, participants: people }]));
assert.throws(() => computeBalances(people, [{ title: "x", payer: "أحمد", amountCents: 0, participants: people }]));

console.log("all tests passed ✅");
