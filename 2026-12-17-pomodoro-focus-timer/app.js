"use strict";

/* Pomodoro Focus Timer — original code, no dependencies.
   Pure helpers are exported for Node tests; DOM code only runs in a browser. */

var MODES = {
  focus: { label: "تركيز", labelEn: "Focus", defaultMinutes: 25 },
  short: { label: "استراحة قصيرة", labelEn: "Short break", defaultMinutes: 5 },
  long: { label: "استراحة طويلة", labelEn: "Long break", defaultMinutes: 15 },
};

/** Clamp a minutes value to a sane 1..180 range; fall back when invalid. */
function clampMinutes(value, fallback) {
  var n = Number(value);
  if (!isFinite(n) || n <= 0) return fallback;
  return Math.min(180, Math.max(1, Math.round(n)));
}

/** Seconds -> "MM:SS" (hours shown as minutes beyond 59, e.g. 90:00). */
function formatTime(totalSeconds) {
  var s = Math.max(0, Math.floor(totalSeconds));
  var m = Math.floor(s / 60);
  var r = s % 60;
  return String(m).padStart(2, "0") + ":" + String(r).padStart(2, "0");
}

/** Percent of the session already elapsed, 0..100. */
function progressPercent(remainingSeconds, totalSeconds) {
  if (!totalSeconds || totalSeconds <= 0) return 0;
  var done = 1 - remainingSeconds / totalSeconds;
  return Math.min(100, Math.max(0, done * 100));
}

/**
 * Mode that follows a finished one.
 * After every `cycle`-th focus session comes a long break,
 * otherwise a short break; after any break comes focus again.
 */
function nextMode(finishedMode, completedFocusSessions, cycle) {
  var every = cycle && cycle > 0 ? cycle : 4;
  if (finishedMode !== "focus") return "focus";
  return completedFocusSessions > 0 && completedFocusSessions % every === 0
    ? "long"
    : "short";
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { MODES, clampMinutes, formatTime, progressPercent, nextMode };
}

if (typeof document !== "undefined") {
  var state = {
    mode: "focus",
    totalSeconds: MODES.focus.defaultMinutes * 60,
    remainingSeconds: MODES.focus.defaultMinutes * 60,
    running: false,
    timerId: null,
    endAt: null,
    completedFocus: 0,
  };

  var els = {};
  ["time", "modeLabel", "startBtn", "resetBtn", "skipBtn", "bar", "sessions",
   "task", "focusMin", "shortMin", "longMin", "status"].forEach(function (id) {
    els[id] = document.getElementById(id);
  });

  function durations() {
    return {
      focus: clampMinutes(els.focusMin.value, MODES.focus.defaultMinutes),
      short: clampMinutes(els.shortMin.value, MODES.short.defaultMinutes),
      long: clampMinutes(els.longMin.value, MODES.long.defaultMinutes),
    };
  }

  function todayKey() {
    return "pomodoro-sessions-" + new Date().toISOString().slice(0, 10);
  }

  function loadSaved() {
    try {
      state.completedFocus = Number(localStorage.getItem(todayKey())) || 0;
      els.task.value = localStorage.getItem("pomodoro-task") || "";
      var saved = JSON.parse(localStorage.getItem("pomodoro-durations") || "null");
      if (saved) {
        els.focusMin.value = clampMinutes(saved.focus, 25);
        els.shortMin.value = clampMinutes(saved.short, 5);
        els.longMin.value = clampMinutes(saved.long, 15);
      }
    } catch (e) { /* storage unavailable: run without persistence */ }
  }

  function save() {
    try {
      localStorage.setItem(todayKey(), String(state.completedFocus));
      localStorage.setItem("pomodoro-task", els.task.value);
      localStorage.setItem("pomodoro-durations", JSON.stringify(durations()));
    } catch (e) { /* ignore */ }
  }

  function render() {
    els.time.textContent = formatTime(state.remainingSeconds);
    els.modeLabel.textContent =
      MODES[state.mode].label + " · " + MODES[state.mode].labelEn;
    els.bar.style.width = progressPercent(state.remainingSeconds, state.totalSeconds) + "%";
    els.sessions.textContent = String(state.completedFocus);
    els.startBtn.textContent = state.running ? "إيقاف مؤقت" : "ابدأ";
    document.title = formatTime(state.remainingSeconds) + " — " + MODES[state.mode].label;
    document.body.dataset.mode = state.mode;
  }

  function setMode(mode) {
    stop();
    state.mode = mode;
    state.totalSeconds = durations()[mode] * 60;
    state.remainingSeconds = state.totalSeconds;
    render();
  }

  function beep() {
    try {
      var ctx = new (window.AudioContext || window.webkitAudioContext)();
      [0, 0.25, 0.5].forEach(function (offset) {
        var osc = ctx.createOscillator();
        var gain = ctx.createGain();
        osc.frequency.value = 880;
        gain.gain.setValueAtTime(0.15, ctx.currentTime + offset);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + offset + 0.2);
        osc.connect(gain).connect(ctx.destination);
        osc.start(ctx.currentTime + offset);
        osc.stop(ctx.currentTime + offset + 0.2);
      });
    } catch (e) { /* audio unavailable */ }
  }

  function finish() {
    var finished = state.mode;
    if (finished === "focus") state.completedFocus += 1;
    save();
    beep();
    var next = nextMode(finished, state.completedFocus, 4);
    els.status.textContent =
      finished === "focus"
        ? "خلصت جلسة تركيز 🎉 خد استراحة."
        : "خلصت الاستراحة، يلا نرجع نركز 💪";
    setMode(next);
  }

  function tick() {
    state.remainingSeconds = Math.max(0, Math.round((state.endAt - Date.now()) / 1000));
    render();
    if (state.remainingSeconds <= 0) finish();
  }

  function start() {
    if (state.running) { stop(); render(); return; }
    state.running = true;
    state.endAt = Date.now() + state.remainingSeconds * 1000;
    state.timerId = setInterval(tick, 250);
    els.status.textContent = "";
    render();
  }

  function stop() {
    state.running = false;
    if (state.timerId) clearInterval(state.timerId);
    state.timerId = null;
  }

  els.startBtn.addEventListener("click", start);
  els.resetBtn.addEventListener("click", function () { setMode(state.mode); });
  els.skipBtn.addEventListener("click", function () {
    if (state.mode === "focus") state.completedFocus += 1;
    save();
    setMode(nextMode(state.mode, state.completedFocus, 4));
  });
  document.querySelectorAll("[data-mode-btn]").forEach(function (btn) {
    btn.addEventListener("click", function () { setMode(btn.dataset.modeBtn); });
  });
  [els.focusMin, els.shortMin, els.longMin].forEach(function (input) {
    input.addEventListener("change", function () { save(); if (!state.running) setMode(state.mode); });
  });
  els.task.addEventListener("input", save);
  document.addEventListener("keydown", function (e) {
    if (e.code === "Space" && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) {
      e.preventDefault();
      start();
    }
  });

  loadSaved();
  setMode("focus");
}
