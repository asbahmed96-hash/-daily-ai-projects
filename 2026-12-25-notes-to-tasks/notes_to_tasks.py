#!/usr/bin/env python3
"""Turn Arabic/English lecture or meeting notes into a task list.

No external libraries and no API keys: extraction is rule-based, so the
same input always produces the same output and everything stays local.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path

# A line counts as a task when it is an unchecked checkbox, or when it
# contains one of these action markers (Arabic or English).
ACTION_MARKERS = (
    "todo", "to do", "action:", "must ", "need to", "remember to",
    "مطلوب", "لازم", "يجب", "مهمة:", "تذكير:", "ما تنساش", "متنساش",
    "هعمل", "هنعمل", "ابعت", "راجع", "ذاكر", "حل ", "سلّم", "سلم ",
)
URGENT_WORDS = ("urgent", "asap", "عاجل", "ضروري جدًا", "ضروري جدا", "فورًا", "فورا")
IMPORTANT_WORDS = ("important", "مهم", "أولوية", "اولوية")
DONE_RE = re.compile(r"^\s*[-*]\s*\[[xX]\]\s*")
CHECKBOX_RE = re.compile(r"^\s*[-*]\s*\[\s\]\s*(.+)$")
BULLET_RE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+(.+)$")
ISO_DATE_RE = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
DMY_DATE_RE = re.compile(r"\b(\d{1,2})[/.](\d{1,2})[/.](\d{4})\b")
RELATIVE_DAYS = {
    "today": 0, "النهاردة": 0, "اليوم": 0,
    "tomorrow": 1, "بكرة": 1, "بكره": 1, "غدًا": 1, "غدا": 1,
    "بعد بكرة": 2, "بعد بكره": 2,
}
PRIORITY_ORDER = {"urgent": 0, "important": 1, "normal": 2}


@dataclass
class Task:
    title: str
    priority: str = "normal"      # urgent | important | normal
    due: str | None = None        # ISO date, e.g. 2026-12-30
    source_line: int = 0


def _clean_title(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip(" -–—:،,.")
    # Drop the marker itself when the line starts with it, e.g. "TODO: ...".
    text = re.sub(r"^(todo|to do|action|مطلوب|مهمة|تذكير)\s*[:：-]\s*", "", text, flags=re.I)
    return text.strip()


def _priority(text: str) -> str:
    low = text.lower()
    if any(w in low for w in URGENT_WORDS) or "!!" in text:
        return "urgent"
    if any(w in low for w in IMPORTANT_WORDS) or text.rstrip().endswith("!"):
        return "important"
    return "normal"


def _due_date(text: str, today: date) -> str | None:
    m = ISO_DATE_RE.search(text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
        except ValueError:
            return None
    m = DMY_DATE_RE.search(text)
    if m:
        try:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
        except ValueError:
            return None
    low = text.lower()
    # Longest phrase first so "بعد بكرة" wins over "بكرة".
    for phrase in sorted(RELATIVE_DAYS, key=len, reverse=True):
        if phrase in low:
            return (today + timedelta(days=RELATIVE_DAYS[phrase])).isoformat()
    return None


def extract_tasks(notes: str, today: date | None = None) -> list[Task]:
    """Extract tasks from free-text notes, sorted by priority then due date."""
    today = today or date.today()
    tasks: list[Task] = []
    seen: set[str] = set()
    for number, raw in enumerate(notes.splitlines(), start=1):
        line = raw.strip()
        if not line or DONE_RE.match(line):
            continue
        checkbox = CHECKBOX_RE.match(line)
        bullet = BULLET_RE.match(line)
        body = checkbox.group(1) if checkbox else (bullet.group(1) if bullet else line)
        low = body.lower()
        if not checkbox and not any(marker in low for marker in ACTION_MARKERS):
            continue
        title = _clean_title(body)
        if len(title) < 3:
            continue
        key = title.lower()
        if key in seen:  # same task written twice -> keep the first one
            continue
        seen.add(key)
        tasks.append(Task(title=title, priority=_priority(body),
                          due=_due_date(body, today), source_line=number))
    tasks.sort(key=lambda t: (PRIORITY_ORDER[t.priority], t.due or "9999-12-31",
                              t.source_line))
    return tasks


def to_markdown(tasks: list[Task]) -> str:
    labels = {"urgent": "🔴 عاجل", "important": "🟡 مهم", "normal": "⚪ عادي"}
    lines = ["# قائمة المهام / Task list", ""]
    if not tasks:
        lines.append("_مفيش مهام لقيناها في الملاحظات دي. / No tasks found._")
    for task in tasks:
        due = f" — 📅 {task.due}" if task.due else ""
        lines.append(f"- [ ] {task.title} ({labels[task.priority]}){due}")
    return "\n".join(lines) + "\n"


def to_csv(tasks: list[Task]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["title", "priority", "due", "source_line"])
    for task in tasks:
        writer.writerow([task.title, task.priority, task.due or "", task.source_line])
    return buffer.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="حوّل ملاحظاتك لقائمة مهام / Turn notes into a task list")
    parser.add_argument("input", help="ملف الملاحظات (.txt أو .md) أو - للقراءة من الطرفية")
    parser.add_argument("--format", choices=("md", "json", "csv"), default="md")
    parser.add_argument("-o", "--output", help="ملف الإخراج (الافتراضي: الطباعة على الشاشة)")
    parser.add_argument("--today", help="تاريخ النهاردة بصيغة YYYY-MM-DD لحساب «بكرة» (للاختبار)")
    args = parser.parse_args(argv)

    try:
        notes = sys.stdin.read() if args.input == "-" else \
            Path(args.input).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"مش قادر أقرأ الملف: {exc}", file=sys.stderr)
        return 1
    today = date.fromisoformat(args.today) if args.today else None
    tasks = extract_tasks(notes, today=today)
    rendered = {"md": to_markdown, "csv": to_csv}.get(args.format)
    output = rendered(tasks) if rendered else \
        json.dumps([asdict(t) for t in tasks], ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"اتكتبت {len(tasks)} مهمة في {args.output}")
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
