"use strict";
const assert = require("assert");
const { TEXTS, computeStats, levelFor, pickText } = require("../core.js");

// Perfect typing: 50 correct chars in 60s => (50/5)/1 = 10 WPM, 100% accuracy
let s = computeStats("a".repeat(50), "a".repeat(50), 60);
assert.strictEqual(s.wpm, 10);
assert.strictEqual(s.accuracy, 100);
assert.strictEqual(s.errors, 0);
assert.strictEqual(s.done, true);
assert.strictEqual(s.progress, 100);

// Half wrong: 5 correct of 10 typed in 30s => accuracy 50%, WPM = (5/5)/0.5 = 2
s = computeStats("abcdefghij", "abcdeXXXXX", 30);
assert.strictEqual(s.correct, 5);
assert.strictEqual(s.errors, 5);
assert.strictEqual(s.accuracy, 50);
assert.strictEqual(s.wpm, 2);

// Empty input / zero time never divides by zero
s = computeStats("hello", "", 0);
assert.strictEqual(s.wpm, 0);
assert.strictEqual(s.accuracy, 100);
assert.strictEqual(s.done, false);

// Extra characters beyond the target count as errors
s = computeStats("hi", "hixyz", 10);
assert.strictEqual(s.correct, 2);
assert.strictEqual(s.errors, 3);

// Arabic text works character by character
const ar = TEXTS.ar[0];
s = computeStats(ar, ar, 60);
assert.strictEqual(s.accuracy, 100);
assert.strictEqual(s.done, true);
assert.ok(s.wpm > 0);

// Levels and text picking
assert.ok(levelFor(70).en.includes("Professional"));
assert.ok(levelFor(5).ar.includes("مبتدئ"));
assert.strictEqual(pickText("en", () => 0), TEXTS.en[0]);
assert.strictEqual(pickText("xx", () => 0), TEXTS.ar[0]); // unknown lang falls back to Arabic

console.log("All tests passed ✅");
