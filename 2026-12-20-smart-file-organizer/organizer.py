#!/usr/bin/env python3
"""Smart File Organizer — منظم ملفات ذكي.

يرتب ملفات أي فولدر في فولدرات فرعية حسب نوع الملف (صور، مستندات،
فيديو، صوت، أرشيف، كود، أخرى)، مع:
- وضع معاينة (dry-run) افتراضي: يعرض الخطة من غير ما ينقل حاجة.
- عدم الكتابة فوق أي ملف موجود: الاسم المكرر بياخد رقم تلقائيًا.
- سجل JSON لكل عملية نقل، عشان تقدر تتراجع (undo) عن آخر ترتيب.
- تقرير بملخص: كام ملف في كل تصنيف وحجمهم الإجمالي.

من غير أي مكتبات خارجية — بايثون 3.8+ بس.

Organizes a folder's files into subfolders by type, with a dry-run
preview by default, collision-safe renaming, an undo log, and a summary
report. Standard library only, Python 3.8+.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

CATEGORIES: dict[str, set[str]] = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".ico"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".odt", ".rtf",
                  ".xls", ".xlsx", ".ppt", ".pptx", ".csv"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".webm", ".wmv"},
    "Audio": {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp",
             ".json", ".xml", ".sh", ".bat"},
    "Programs": {".exe", ".msi", ".apk", ".deb", ".dmg"},
}
OTHER = "Other"
LOG_NAME = ".organizer-log.json"


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    for name, exts in CATEGORIES.items():
        if ext in exts:
            return name
    return OTHER


@dataclass
class Move:
    source: Path
    destination: Path


def plan_moves(folder: Path) -> list[Move]:
    """Build the move plan without touching anything on disk."""
    moves: list[Move] = []
    taken: set[Path] = set()
    for item in sorted(folder.iterdir()):
        if not item.is_file() or item.name == LOG_NAME:
            continue
        dest_dir = folder / category_for(item)
        dest = dest_dir / item.name
        counter = 1
        while dest in taken or (dest.exists() and dest.resolve() != item.resolve()):
            dest = dest_dir / f"{item.stem} ({counter}){item.suffix}"
            counter += 1
        taken.add(dest)
        moves.append(Move(item, dest))
    return moves


def apply_moves(moves: list[Move], folder: Path) -> Path:
    """Execute the plan and write the undo log. Returns the log path."""
    records = []
    for move in moves:
        move.destination.parent.mkdir(exist_ok=True)
        shutil.move(str(move.source), str(move.destination))
        records.append({
            "from": str(move.source.relative_to(folder)),
            "to": str(move.destination.relative_to(folder)),
        })
    log_path = folder / LOG_NAME
    log_path.write_text(
        json.dumps(
            {"organized_at": datetime.now().isoformat(timespec="seconds"),
             "moves": records},
            ensure_ascii=False, indent=2,
        ),
        encoding="utf-8",
    )
    return log_path


def undo(folder: Path) -> int:
    """Reverse the last organization recorded in the log. Returns count."""
    log_path = folder / LOG_NAME
    if not log_path.exists():
        raise FileNotFoundError(f"No undo log found in {folder}")
    data = json.loads(log_path.read_text(encoding="utf-8"))
    restored = 0
    for record in reversed(data["moves"]):
        current = folder / record["to"]
        original = folder / record["from"]
        if current.exists() and not original.exists():
            shutil.move(str(current), str(original))
            restored += 1
    log_path.unlink()
    return restored


def summarize(moves: list[Move]) -> dict[str, dict[str, int]]:
    summary: dict[str, dict[str, int]] = {}
    for move in moves:
        cat = move.destination.parent.name
        entry = summary.setdefault(cat, {"files": 0, "bytes": 0})
        entry["files"] += 1
        entry["bytes"] += move.source.stat().st_size
    return summary


def human_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"  # pragma: no cover


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Organize a folder's files into subfolders by type.")
    parser.add_argument("folder", help="Folder to organize (e.g. ~/Downloads)")
    parser.add_argument("--apply", action="store_true",
                        help="Actually move the files (default: preview only)")
    parser.add_argument("--undo", action="store_true",
                        help="Undo the last organization in this folder")
    args = parser.parse_args(argv)

    folder = Path(args.folder).expanduser()
    if not folder.is_dir():
        print(f"Error: {folder} is not a folder.", file=sys.stderr)
        return 1

    if args.undo:
        try:
            count = undo(folder)
        except FileNotFoundError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        print(f"Restored {count} file(s) to their original place.")
        return 0

    moves = plan_moves(folder)
    if not moves:
        print("Nothing to organize — no loose files in this folder.")
        return 0

    for move in moves:
        print(f"  {move.source.name}  ->  {move.destination.parent.name}/"
              f"{move.destination.name}")
    print()
    for cat, info in sorted(summarize(moves).items()):
        print(f"{cat}: {info['files']} file(s), {human_size(info['bytes'])}")

    if args.apply:
        apply_moves(moves, folder)
        print(f"\nDone: moved {len(moves)} file(s). "
              f"Undo anytime with: python organizer.py \"{folder}\" --undo")
    else:
        print(f"\nPreview only — nothing was moved. "
              f"Re-run with --apply to organize {len(moves)} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
