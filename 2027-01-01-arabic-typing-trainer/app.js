"use strict";
const $ = (id) => document.getElementById(id);
let target = "";
let startAt = null;
let timer = null;
let finished = false;

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function renderTarget(typed) {
  let html = "";
  for (let i = 0; i < target.length; i++) {
    const ch = escapeHtml(target[i]);
    if (i < typed.length) html += `<span class="${typed[i] === target[i] ? "ok" : "bad"}">${ch}</span>`;
    else if (i === typed.length) html += `<span class="current">${ch}</span>`;
    else html += ch;
  }
  $("target").innerHTML = html;
}

function elapsed() { return startAt ? (Date.now() - startAt) / 1000 : 0; }

function update() {
  const typed = $("input").value;
  const s = computeStats(target, typed, elapsed());
  renderTarget(typed);
  $("wpm").textContent = s.wpm;
  $("accuracy").textContent = s.accuracy + "%";
  $("errors").textContent = s.errors;
  $("time").textContent = elapsed().toFixed(1);
  $("progressFill").style.width = s.progress + "%";
  if (s.done && !finished) finish(s);
}

function finish(s) {
  finished = true;
  clearInterval(timer);
  $("input").disabled = true;
  const lvl = levelFor(s.wpm);
  $("result").hidden = false;
  $("result").textContent = `خلصت! سرعتك ${s.wpm} كلمة/دقيقة بدقة ${s.accuracy}% — مستواك: ${lvl.ar}`;
  const lang = $("lang").value;
  const key = "typing-best-" + lang;
  const prev = Number(localStorage.getItem(key) || 0);
  if (s.wpm > prev) localStorage.setItem(key, String(s.wpm));
  showBest();
}

function showBest() {
  const lang = $("lang").value;
  const best = localStorage.getItem("typing-best-" + lang);
  $("best").textContent = best ? `أفضل نتيجة ليك (${lang === "ar" ? "عربي" : "English"}): ${best} كلمة/دقيقة` : "";
}

function reset(newText) {
  clearInterval(timer);
  startAt = null; finished = false;
  if (newText) target = pickText($("lang").value);
  const rtl = $("lang").value === "ar";
  $("target").dir = rtl ? "rtl" : "ltr";
  $("input").dir = rtl ? "rtl" : "ltr";
  $("input").value = "";
  $("input").disabled = false;
  $("result").hidden = true;
  showBest();
  update();
  $("input").focus();
}

$("input").addEventListener("input", () => {
  if (!startAt && $("input").value.length > 0) {
    startAt = Date.now();
    timer = setInterval(update, 100);
  }
  update();
});
$("input").addEventListener("paste", (e) => e.preventDefault());
$("newText").addEventListener("click", () => reset(true));
$("restart").addEventListener("click", () => reset(false));
$("lang").addEventListener("change", () => reset(true));

reset(true);
