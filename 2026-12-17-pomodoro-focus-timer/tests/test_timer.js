"use strict";
const assert = require("assert");
const { clampMinutes, formatTime, progressPercent, nextMode } = require("../app.js");

// formatTime
assert.strictEqual(formatTime(0), "00:00");
assert.strictEqual(formatTime(65), "01:05");
assert.strictEqual(formatTime(25 * 60), "25:00");
assert.strictEqual(formatTime(90 * 60), "90:00");
assert.strictEqual(formatTime(-5), "00:00");

// clampMinutes
assert.strictEqual(clampMinutes(25, 5), 25);
assert.strictEqual(clampMinutes(0, 5), 5);
assert.strictEqual(clampMinutes("abc", 15), 15);
assert.strictEqual(clampMinutes(999, 25), 180);
assert.strictEqual(clampMinutes(4.6, 25), 5);

// progressPercent
assert.strictEqual(progressPercent(1500, 1500), 0);
assert.strictEqual(progressPercent(750, 1500), 50);
assert.strictEqual(progressPercent(0, 1500), 100);
assert.strictEqual(progressPercent(10, 0), 0);

// nextMode: short break normally, long break every 4th focus, focus after breaks
assert.strictEqual(nextMode("focus", 1, 4), "short");
assert.strictEqual(nextMode("focus", 4, 4), "long");
assert.strictEqual(nextMode("focus", 8, 4), "long");
assert.strictEqual(nextMode("focus", 0, 4), "short");
assert.strictEqual(nextMode("short", 4, 4), "focus");
assert.strictEqual(nextMode("long", 4, 4), "focus");

console.log("All tests passed ✅");
