"use strict";
/* Arabic Typing Trainer — core logic (browser + Node, no dependencies). */

const TEXTS = {
  ar: [
    "المذاكرة اليومية الصغيرة أفضل من المذاكرة الطويلة قبل الامتحان بيوم واحد",
    "تعلم البرمجة يحتاج صبرا وممارسة كل يوم وكتابة كود بنفسك وليس المشاهدة فقط",
    "الطالب الناجح ينظم وقته ويكتب مهامه ويبدأ بالأهم ثم الأقل أهمية",
    "القراءة تفتح أبوابا جديدة وتساعدك على فهم العالم من حولك بشكل أعمق",
    "عندما تكتب بسرعة ودقة توفر وقتا كبيرا في الدراسة والعمل على الحاسوب",
  ],
  en: [
    "small daily practice beats long cramming the night before the exam",
    "learning to code takes patience and writing code yourself every day",
    "a good student plans the day and starts with the most important task",
    "reading opens new doors and helps you understand the world around you",
    "fast and accurate typing saves a lot of time in study and in work",
  ],
};

/**
 * Compare typed text with the target and compute speed/accuracy.
 * WPM uses the standard convention: 5 correct characters = 1 word.
 */
function computeStats(target, typed, elapsedSeconds) {
  const t = String(target || "");
  const u = String(typed || "");
  const seconds = Math.max(0, Number(elapsedSeconds) || 0);
  let correct = 0;
  const compared = Math.min(t.length, u.length);
  for (let i = 0; i < compared; i++) {
    if (u[i] === t[i]) correct++;
  }
  const errors = compared - correct + Math.max(0, u.length - t.length);
  const accuracy = u.length === 0 ? 100 : Math.round((correct / u.length) * 1000) / 10;
  const minutes = seconds / 60;
  const wpm = minutes > 0 ? Math.round(((correct / 5) / minutes) * 10) / 10 : 0;
  const cpm = minutes > 0 ? Math.round(correct / minutes) : 0;
  const progress = t.length === 0 ? 0 : Math.min(100, Math.round((u.length / t.length) * 100));
  return { correct, errors, accuracy, wpm, cpm, progress, done: u.length >= t.length && t.length > 0 };
}

function levelFor(wpm) {
  if (wpm >= 60) return { ar: "محترف 🏆", en: "Professional" };
  if (wpm >= 45) return { ar: "سريع جدًا ⚡", en: "Very fast" };
  if (wpm >= 35) return { ar: "سريع", en: "Fast" };
  if (wpm >= 25) return { ar: "متوسط", en: "Average" };
  if (wpm >= 15) return { ar: "بيتحسّن", en: "Improving" };
  return { ar: "مبتدئ — كمّل تدريب 💪", en: "Beginner — keep practicing" };
}

function pickText(lang, random) {
  const list = TEXTS[lang] || TEXTS.ar;
  const r = typeof random === "function" ? random() : Math.random();
  return list[Math.min(list.length - 1, Math.floor(r * list.length))];
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { TEXTS, computeStats, levelFor, pickText };
}
