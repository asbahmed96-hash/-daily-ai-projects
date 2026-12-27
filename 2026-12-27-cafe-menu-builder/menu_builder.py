#!/usr/bin/env python3
"""Cafe Menu Builder — turn a JSON menu into one self-contained HTML page.

No dependencies, no server, no API keys. The generated page works offline,
supports Arabic (RTL) and English, live search, category filters, and print.
"""
import argparse
import html
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


def parse_price(value, where):
    try:
        price = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{where}: price must be a number, got {value!r}")
    if price < 0:
        raise ValueError(f"{where}: price cannot be negative")
    return price


def format_price(price, currency):
    text = f"{price:,.2f}".rstrip("0").rstrip(".")
    return f"{text} {currency}".strip()


def validate_menu(data):
    if not isinstance(data, dict):
        raise ValueError("menu file must contain a JSON object")
    name = str(data.get("name", "")).strip()
    if not name:
        raise ValueError("menu 'name' is required")
    categories = data.get("categories")
    if not isinstance(categories, list) or not categories:
        raise ValueError("menu 'categories' must be a non-empty list")
    seen = set()
    clean_categories = []
    for ci, cat in enumerate(categories):
        if not isinstance(cat, dict):
            raise ValueError(f"category #{ci + 1} must be an object")
        title = str(cat.get("title", "")).strip()
        if not title:
            raise ValueError(f"category #{ci + 1} needs a 'title'")
        items = cat.get("items")
        if not isinstance(items, list) or not items:
            raise ValueError(f"category '{title}' needs a non-empty 'items' list")
        clean_items = []
        for ii, item in enumerate(items):
            where = f"{title} item #{ii + 1}"
            if not isinstance(item, dict):
                raise ValueError(f"{where} must be an object")
            item_name = str(item.get("name", "")).strip()
            if not item_name:
                raise ValueError(f"{where} needs a 'name'")
            key = (title.lower(), item_name.lower())
            if key in seen:
                raise ValueError(f"duplicate item '{item_name}' in category '{title}'")
            seen.add(key)
            if "price" not in item:
                raise ValueError(f"{where} ('{item_name}') needs a 'price'")
            tags = item.get("tags", [])
            if not isinstance(tags, list):
                raise ValueError(f"{where}: 'tags' must be a list")
            clean_items.append({
                "name": item_name,
                "description": str(item.get("description", "")).strip(),
                "price": parse_price(item["price"], where),
                "tags": [str(t).strip() for t in tags if str(t).strip()],
                "available": bool(item.get("available", True)),
                "popular": bool(item.get("popular", False)),
            })
        clean_categories.append({"title": title, "items": clean_items})
    lang = str(data.get("lang", "ar")).lower()
    if lang not in ("ar", "en"):
        raise ValueError("'lang' must be 'ar' or 'en'")
    return {
        "name": name,
        "tagline": str(data.get("tagline", "")).strip(),
        "currency": str(data.get("currency", "ج.م" if lang == "ar" else "EGP")).strip(),
        "lang": lang,
        "categories": clean_categories,
    }


LABELS = {
    "ar": {"search": "ابحث في المنيو…", "all": "الكل", "popular": "الأكثر طلبًا",
           "unavailable": "غير متاح حاليًا", "empty": "لا توجد نتائج مطابقة"},
    "en": {"search": "Search the menu…", "all": "All", "popular": "Popular",
           "unavailable": "Currently unavailable", "empty": "No matching items"},
}

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,'Segoe UI',Tahoma,Arial,sans-serif;background:#faf6f0;color:#26221d}
header{text-align:center;padding:2rem 1rem 1rem}h1{margin:0;font-size:2rem}.tagline{color:#7a6a55;margin:.4rem 0 0}
.controls{position:sticky;top:0;background:#faf6f0;padding:.8rem 1rem;max-width:820px;margin:auto}
input{width:100%;padding:.7rem 1rem;border:1px solid #d8cbb8;border-radius:999px;font-size:1rem;background:#fff}
.filters{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.6rem}
.filters button{border:1px solid #d8cbb8;background:#fff;border-radius:999px;padding:.35rem .9rem;cursor:pointer;font-size:.95rem}
.filters button.active{background:#8a5a2b;color:#fff;border-color:#8a5a2b}
main{max-width:820px;margin:auto;padding:0 1rem 3rem}h2{border-bottom:2px solid #e5d9c5;padding-bottom:.3rem;margin-top:2rem}
.item{display:flex;justify-content:space-between;gap:1rem;background:#fff;border:1px solid #eee2d0;border-radius:14px;padding:.9rem 1rem;margin:.6rem 0}
.item.unavailable{opacity:.45}.item h3{margin:0;font-size:1.05rem}.desc{color:#7a6a55;margin:.25rem 0 0;font-size:.92rem}
.price{font-weight:700;color:#8a5a2b;white-space:nowrap}.badge{display:inline-block;background:#f3e3c8;color:#8a5a2b;border-radius:999px;padding:.05rem .55rem;font-size:.78rem;margin-inline-start:.4rem}
.tag{display:inline-block;background:#f1ece3;border-radius:999px;padding:.05rem .55rem;font-size:.78rem;margin:.35rem .25rem 0 0;color:#6b5d49}
#empty{text-align:center;color:#7a6a55;display:none;padding:2rem}
@media print{.controls{display:none}body{background:#fff}.item{break-inside:avoid}}
"""

JS = """
const q=document.getElementById('search'),empty=document.getElementById('empty');
let cat='all';
function apply(){let visible=0;
 document.querySelectorAll('section').forEach(s=>{
  let shown=0;
  s.querySelectorAll('.item').forEach(it=>{
   const ok=(cat==='all'||s.dataset.cat===cat)&&it.textContent.toLowerCase().includes(q.value.trim().toLowerCase());
   it.style.display=ok?'':'none';if(ok){shown++;visible++}});
  s.style.display=shown?'':'none'});
 empty.style.display=visible?'none':'block'}
q.addEventListener('input',apply);
document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{
 document.querySelectorAll('.filters button').forEach(x=>x.classList.remove('active'));
 b.classList.add('active');cat=b.dataset.cat;apply()}));
"""


def render_html(menu):
    lang = menu["lang"]
    labels = LABELS[lang]
    direction = "rtl" if lang == "ar" else "ltr"
    esc = html.escape
    buttons = [f'<button class="active" data-cat="all">{esc(labels["all"])}</button>']
    sections = []
    for cat in menu["categories"]:
        buttons.append(f'<button data-cat="{esc(cat["title"], quote=True)}">{esc(cat["title"])}</button>')
        cards = []
        for item in cat["items"]:
            badge = f'<span class="badge">{esc(labels["popular"])}</span>' if item["popular"] else ""
            desc = f'<p class="desc">{esc(item["description"])}</p>' if item["description"] else ""
            tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in item["tags"])
            note = "" if item["available"] else f'<p class="desc">{esc(labels["unavailable"])}</p>'
            cls = "item" if item["available"] else "item unavailable"
            cards.append(
                f'<article class="{cls}"><div><h3>{esc(item["name"])}{badge}</h3>{desc}{tags}{note}</div>'
                f'<div class="price">{esc(format_price(item["price"], menu["currency"]))}</div></article>'
            )
        sections.append(
            f'<section data-cat="{esc(cat["title"], quote=True)}"><h2>{esc(cat["title"])}</h2>'
            + "".join(cards) + "</section>"
        )
    tagline = f'<p class="tagline">{esc(menu["tagline"])}</p>' if menu["tagline"] else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{direction}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(menu["name"])}</title><style>{CSS}</style></head>
<body>
<header><h1>{esc(menu["name"])}</h1>{tagline}</header>
<div class="controls"><input id="search" type="search" placeholder="{esc(labels["search"], quote=True)}">
<div class="filters">{''.join(buttons)}</div></div>
<main>{''.join(sections)}<p id="empty">{esc(labels["empty"])}</p></main>
<script>{JS}</script>
</body></html>
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build a cafe/restaurant menu page from JSON.")
    parser.add_argument("menu_json", help="path to the menu JSON file")
    parser.add_argument("-o", "--output", default="menu.html", help="output HTML path (default: menu.html)")
    args = parser.parse_args(argv)
    try:
        data = json.loads(Path(args.menu_json).read_text(encoding="utf-8"))
        menu = validate_menu(data)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    Path(args.output).write_text(render_html(menu), encoding="utf-8")
    total = sum(len(c["items"]) for c in menu["categories"])
    print(f"Built {args.output}: {len(menu['categories'])} categories, {total} items.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
