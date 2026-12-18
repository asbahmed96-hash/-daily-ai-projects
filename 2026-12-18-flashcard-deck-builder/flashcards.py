#!/usr/bin/env python3
"""Flashcard Deck Builder — حوّل ملاحظاتك لبطاقات مذاكرة.

Reads a CSV/TSV file with ``front,back,tags`` columns and produces:
  * ``flashcards.html`` — a printable deck (open in any browser, Ctrl+P)
  * ``anki.tsv``        — ready to import into Anki (File > Import)
  * ``deck.json``       — the deck as structured data

Standard library only. No API keys, no internet needed.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import random
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Card:
    front: str
    back: str
    tags: tuple[str, ...] = field(default_factory=tuple)


class DeckError(ValueError):
    """Raised when the input file cannot be turned into a deck."""


_FRONT_ALIASES = {"front", "question", "term", "word", "السؤال", "الكلمة"}
_BACK_ALIASES = {"back", "answer", "definition", "meaning", "الإجابة", "المعنى"}
_TAGS_ALIASES = {"tags", "tag", "category", "التصنيف"}


def _pick(row: dict, aliases: set[str]) -> str:
    for key, value in row.items():
        if key is not None and key.strip().lower() in aliases:
            return (value or "").strip()
    return ""


def _parse_tags(raw: str) -> tuple[str, ...]:
    parts = [p.strip() for chunk in raw.split(";") for p in chunk.split("|")]
    seen: list[str] = []
    for part in parts:
        if part and part not in seen:
            seen.append(part)
    return tuple(seen)


def parse_deck(text: str, delimiter: str = ",") -> list[Card]:
    """Parse CSV/TSV text into cards, rejecting empty or duplicate fronts."""
    reader = csv.DictReader(text.splitlines(), delimiter=delimiter)
    if reader.fieldnames is None:
        raise DeckError("الملف فاضي / the file is empty")
    headers = {h.strip().lower() for h in reader.fieldnames if h}
    if not (headers & _FRONT_ALIASES) or not (headers & _BACK_ALIASES):
        raise DeckError(
            "لازم عمودين front و back (أو question و answer) / "
            "the file needs front and back columns (or question and answer)"
        )

    cards: list[Card] = []
    seen: dict[str, int] = {}
    problems: list[str] = []
    for line_no, row in enumerate(reader, start=2):  # line 1 is the header
        front = _pick(row, _FRONT_ALIASES)
        back = _pick(row, _BACK_ALIASES)
        if not front and not back:
            continue  # blank line
        if not front or not back:
            problems.append(f"سطر {line_no}: front أو back فاضي / empty front or back")
            continue
        key = " ".join(front.casefold().split())
        if key in seen:
            problems.append(
                f"سطر {line_no}: مكرر مع سطر {seen[key]} ({front!r}) / duplicate front"
            )
            continue
        seen[key] = line_no
        cards.append(Card(front, back, _parse_tags(_pick(row, _TAGS_ALIASES))))

    if problems:
        raise DeckError("\n".join(problems))
    if not cards:
        raise DeckError("مفيش بطاقات صالحة في الملف / no valid cards found")
    return cards


def deck_stats(cards: list[Card]) -> dict:
    tags = Counter(tag for card in cards for tag in card.tags)
    return {"cards": len(cards), "tags": dict(sorted(tags.items()))}


def _anki_field(text: str) -> str:
    return text.replace("\t", " ").replace("\r\n", "<br>").replace("\n", "<br>")


def to_anki_tsv(cards: list[Card]) -> str:
    """Anki import format: front <TAB> back <TAB> space-separated tags."""
    lines = []
    for card in cards:
        tags = " ".join(tag.replace(" ", "_") for tag in card.tags)
        lines.append("\t".join([_anki_field(card.front), _anki_field(card.back), tags]))
    return "\n".join(lines) + "\n"


def _html_text(text: str) -> str:
    return html.escape(text).replace("\n", "<br>")


def to_html(cards: list[Card], title: str) -> str:
    """A self-contained printable page: question side, then answer side."""
    def side(kind: str, label: str, pick) -> str:
        cells = "\n".join(
            f'      <section class="card {kind}" dir="auto">'
            f'<span class="num">{i}</span><p>{_html_text(pick(c))}</p>'
            + (f'<small>{_html_text(" · ".join(c.tags))}</small>' if c.tags else "")
            + "</section>"
            for i, c in enumerate(cards, start=1)
        )
        return f'    <h2>{label}</h2>\n    <div class="grid">\n{cells}\n    </div>'

    safe_title = html.escape(title)
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>{safe_title}</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 24px; color: #1a1a1a; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 12px; }}
  .card {{ border: 1.5px dashed #999; border-radius: 10px; padding: 18px 14px; min-height: 110px;
           display: flex; flex-direction: column; justify-content: center; text-align: center;
           break-inside: avoid; position: relative; }}
  .card p {{ font-size: 1.15rem; margin: 0; overflow-wrap: anywhere; }}
  .card small {{ color: #666; margin-top: 8px; }}
  .num {{ position: absolute; top: 6px; inset-inline-start: 10px; color: #999; font-size: .8rem; }}
  .back {{ background: #f6f8ff; }}
  @media print {{ h2 {{ break-before: page; }} h2:first-of-type {{ break-before: auto; }} }}
</style>
</head>
<body>
  <h1 dir="auto">{safe_title}</h1>
  <p>{len(cards)} بطاقة / cards — اطبع الصفحة وقصّ على الخطوط المتقطعة، أو استورد anki.tsv في Anki.</p>
{side("front", "الوش — الأسئلة / Fronts", lambda c: c.front)}
{side("back", "الضهر — الإجابات / Backs", lambda c: c.back)}
</body>
</html>
"""


def build(input_path: Path, out_dir: Path, title: str,
          shuffle_seed: int | None = None) -> dict:
    delimiter = "\t" if input_path.suffix.lower() == ".tsv" else ","
    cards = parse_deck(input_path.read_text(encoding="utf-8-sig"), delimiter)
    if shuffle_seed is not None:
        random.Random(shuffle_seed).shuffle(cards)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "flashcards.html").write_text(to_html(cards, title), encoding="utf-8")
    (out_dir / "anki.tsv").write_text(to_anki_tsv(cards), encoding="utf-8")
    (out_dir / "deck.json").write_text(
        json.dumps(
            {"title": title,
             "cards": [{"front": c.front, "back": c.back, "tags": list(c.tags)}
                       for c in cards]},
            ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    return deck_stats(cards)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="حوّل CSV/TSV لبطاقات مذاكرة جاهزة للطباعة ولـ Anki")
    parser.add_argument("input", type=Path, help="ملف CSV أو TSV فيه front,back,tags")
    parser.add_argument("-o", "--out-dir", type=Path, default=Path("deck"),
                        help="فولدر الناتج (الافتراضي: deck)")
    parser.add_argument("--title", default="بطاقات مذاكرة / Flashcards")
    parser.add_argument("--shuffle", type=int, metavar="SEED",
                        help="اخلط ترتيب البطاقات برقم ثابت عشان النتيجة تتكرر")
    args = parser.parse_args(argv)

    try:
        stats = build(args.input, args.out_dir, args.title, args.shuffle)
    except (DeckError, OSError) as exc:
        print(f"خطأ: {exc}", file=sys.stderr)
        return 1
    tags = "، ".join(f"{name} ({n})" for name, n in stats["tags"].items()) or "—"
    print(f"تمام ✅ {stats['cards']} بطاقة في {args.out_dir}/ "
          f"(flashcards.html + anki.tsv + deck.json)")
    print(f"التصنيفات: {tags}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
