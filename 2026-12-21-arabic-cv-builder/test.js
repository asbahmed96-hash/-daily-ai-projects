"use strict";
const assert = require("node:assert");
const { escapeHtml, parseSkills, parseEntries, validateCv, buildCvHtml, EXAMPLE } =
  require("./app.js");

// escapeHtml neutralizes markup
assert.strictEqual(escapeHtml('<b>"x"</b> &'), "&lt;b&gt;&quot;x&quot;&lt;/b&gt; &amp;");

// parseSkills: Arabic + English commas, dedupe, trim
assert.deepStrictEqual(parseSkills("HTML, CSS، html , , Git"), ["HTML", "CSS", "Git"]);
assert.deepStrictEqual(parseSkills(""), []);

// parseEntries: full line, missing fields, blank lines
const entries = parseEntries(
  "متدرب | شركة مثال | صيف 2026 | عملت كذا\n\nمسمى بس\n| | |");
assert.deepStrictEqual(entries, [
  { title: "متدرب", place: "شركة مثال", period: "صيف 2026", details: "عملت كذا" },
  { title: "مسمى بس", place: "", period: "", details: "" },
]);

// validateCv
assert.deepStrictEqual(validateCv(EXAMPLE), []);
assert.strictEqual(validateCv({ name: "  " }).length, 1);
assert.strictEqual(validateCv({ name: "أ", email: "not-an-email" }).length, 1);
assert.deepStrictEqual(validateCv({ name: "أ", email: "" }), []);

// buildCvHtml: sections present, empty sections omitted, user text escaped
const html = buildCvHtml(EXAMPLE);
for (const needle of ["سارة محمد", "الخبرات", "التعليم", "المهارات", "اللغات", "JavaScript"]) {
  assert.ok(html.includes(needle), `missing: ${needle}`);
}
const minimal = buildCvHtml({ name: "<script>alert(1)</script>" });
assert.ok(!minimal.includes("<script>"), "name must be escaped");
assert.ok(!minimal.includes("الخبرات"), "empty section must be omitted");
assert.ok(!minimal.includes("المهارات"), "empty skills must be omitted");

console.log("All tests passed ✅");
