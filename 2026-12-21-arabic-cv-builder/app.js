"use strict";
/* Arabic CV Builder — pure logic + browser wiring. No libraries. */

function escapeHtml(text) {
  return String(text == null ? "" : text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

/** "Python, Excel، تصميم" -> ["Python", "Excel", "تصميم"] (deduped, order kept) */
function parseSkills(text) {
  const seen = new Set();
  const out = [];
  for (const part of String(text || "").split(/[,،\n]/)) {
    const skill = part.trim();
    if (skill && !seen.has(skill.toLowerCase())) {
      seen.add(skill.toLowerCase());
      out.push(skill);
    }
  }
  return out;
}

/**
 * One entry per line, fields separated by "|":
 *   المسمى الوظيفي | الشركة | 2024 - الآن | وصف مختصر
 * Missing fields become empty strings; blank lines are skipped.
 */
function parseEntries(text) {
  return String(text || "")
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => {
      const [title = "", place = "", period = "", details = ""] =
        line.split("|").map((s) => s.trim());
      return { title, place, period, details };
    })
    .filter((e) => e.title || e.place);
}

function validateCv(data) {
  const errors = [];
  if (!String(data.name || "").trim()) errors.push("الاسم مطلوب");
  const email = String(data.email || "").trim();
  if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    errors.push("البريد الإلكتروني شكله مش صح");
  }
  return errors;
}

function entryHtml(entry) {
  const head = [entry.title, entry.place].filter(Boolean).join(" — ");
  const period = entry.period
    ? `<span class="period">${escapeHtml(entry.period)}</span>`
    : "";
  const details = entry.details
    ? `<p>${escapeHtml(entry.details)}</p>`
    : "";
  return `<div class="entry"><div class="entry-head"><strong>${escapeHtml(head)}</strong>${period}</div>${details}</div>`;
}

function sectionHtml(title, inner) {
  return inner ? `<section><h2>${escapeHtml(title)}</h2>${inner}</section>` : "";
}

/** Build the printable CV markup from plain data. All user text is escaped. */
function buildCvHtml(data) {
  const contact = [data.email, data.phone, data.city]
    .map((v) => String(v || "").trim())
    .filter(Boolean)
    .map(escapeHtml)
    .join(" &nbsp;•&nbsp; ");
  const skills = parseSkills(data.skills);
  const skillsHtml = skills.length
    ? `<ul class="skills">${skills.map((s) => `<li>${escapeHtml(s)}</li>`).join("")}</ul>`
    : "";
  const experience = parseEntries(data.experience).map(entryHtml).join("");
  const education = parseEntries(data.education).map(entryHtml).join("");
  const languages = parseSkills(data.languages);
  const languagesHtml = languages.length
    ? `<p>${languages.map(escapeHtml).join("، ")}</p>`
    : "";

  return [
    `<header><h1>${escapeHtml(data.name || "الاسم")}</h1>`,
    data.title ? `<p class="job-title">${escapeHtml(data.title)}</p>` : "",
    contact ? `<p class="contact">${contact}</p>` : "",
    `</header>`,
    sectionHtml("نبذة عني", data.summary ? `<p>${escapeHtml(data.summary)}</p>` : ""),
    sectionHtml("الخبرات", experience),
    sectionHtml("التعليم", education),
    sectionHtml("المهارات", skillsHtml),
    sectionHtml("اللغات", languagesHtml),
  ].join("\n");
}

const EXAMPLE = {
  name: "سارة محمد",
  title: "مطوّرة واجهات ويب",
  email: "sara@example.com",
  phone: "01000000000",
  city: "القاهرة",
  summary: "طالبة تكنولوجيا معلومات بحب أبني صفحات ويب بسيطة وسريعة، وبدوّر على تدريب صيفي.",
  experience: "متدربة تطوير ويب | شركة مثال | صيف 2026 | بنيت صفحات هبوط بـ HTML وCSS",
  education: "بكالوريوس تكنولوجيا المعلومات | جامعة مثال | 2026 - 2030 |",
  skills: "HTML, CSS, JavaScript, Git",
  languages: "العربية (لغة أم)، الإنجليزية (جيد)",
};

if (typeof module !== "undefined" && module.exports) {
  module.exports = { escapeHtml, parseSkills, parseEntries, validateCv, buildCvHtml, EXAMPLE };
}

/* ---------------- Browser wiring (skipped under Node) ---------------- */
if (typeof document !== "undefined") {
  const FIELDS = ["name", "title", "email", "phone", "city", "summary",
    "experience", "education", "skills", "languages"];
  const $ = (id) => document.getElementById(id);

  function readForm() {
    const data = {};
    for (const f of FIELDS) data[f] = $(f).value;
    return data;
  }
  function fillForm(data) {
    for (const f of FIELDS) $(f).value = data[f] || "";
    render();
  }
  function render() {
    const data = readForm();
    $("preview").innerHTML = buildCvHtml(data);
    const errors = validateCv(data);
    $("errors").textContent = errors.join(" • ");
    $("printBtn").disabled = errors.length > 0;
  }

  document.addEventListener("DOMContentLoaded", () => {
    for (const f of FIELDS) $(f).addEventListener("input", render);
    $("exampleBtn").addEventListener("click", () => fillForm(EXAMPLE));
    $("clearBtn").addEventListener("click", () => fillForm({}));
    $("printBtn").addEventListener("click", () => window.print());
    $("saveBtn").addEventListener("click", () => {
      const blob = new Blob([JSON.stringify(readForm(), null, 2)],
        { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "my-cv.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
    $("loadInput").addEventListener("change", (event) => {
      const file = event.target.files[0];
      if (!file) return;
      file.text().then((text) => {
        try { fillForm(JSON.parse(text)); }
        catch { $("errors").textContent = "الملف ده مش JSON سليم"; }
      });
    });
    fillForm(EXAMPLE);
  });
}
