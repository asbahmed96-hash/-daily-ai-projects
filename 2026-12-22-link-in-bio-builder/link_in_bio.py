#!/usr/bin/env python3
"""Link-in-Bio Builder — turn a small JSON profile into one standalone HTML page.

No server, no dependencies (Python standard library only). The generated page
works offline, supports Arabic (RTL) and English (LTR), four colour themes,
a share/copy button, and safe URL validation so a ``javascript:`` link can
never slip into the output.

Usage:
    python3 link_in_bio.py --init profile.json          # starter file
    python3 link_in_bio.py profile.json -o index.html   # build the page
    python3 link_in_bio.py profile.json --theme forest  # override theme
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

THEMES = {
    "midnight": {"bg": "#0f172a", "card": "#1e293b", "text": "#f1f5f9",
                 "muted": "#94a3b8", "accent": "#38bdf8"},
    "sand": {"bg": "#faf6ef", "card": "#ffffff", "text": "#292524",
             "muted": "#78716c", "accent": "#b45309"},
    "forest": {"bg": "#052e22", "card": "#064e3b", "text": "#ecfdf5",
               "muted": "#a7f3d0", "accent": "#34d399"},
    "rose": {"bg": "#fff1f2", "card": "#ffffff", "text": "#4c0519",
             "muted": "#9f1239", "accent": "#e11d48"},
}

ALLOWED_SCHEMES = {"http", "https", "mailto", "tel"}

STARTER = {
    "name": "اسمك هنا",
    "bio": "سطر واحد يعرف الناس بيك وباللي بتقدمه",
    "lang": "ar",
    "theme": "midnight",
    "avatar_url": "",
    "links": [
        {"title": "واتساب — اطلب أو اسأل", "url": "https://wa.me/201000000000",
         "subtitle": "رد في أوقات العمل"},
        {"title": "إنستغرام", "url": "https://instagram.com/yourname"},
        {"title": "أحدث شغل ليا", "url": "https://example.com/work",
         "subtitle": "شوف أمثلة قبل ما تطلب"},
    ],
}


class ProfileError(ValueError):
    """Raised when the profile JSON is not usable."""


def validate_url(url: str, where: str) -> str:
    url = (url or "").strip()
    if not url:
        raise ProfileError(f"{where}: الرابط فاضي / empty URL")
    scheme = urlparse(url).scheme.lower()
    if scheme not in ALLOWED_SCHEMES:
        raise ProfileError(
            f"{where}: نوع رابط غير مسموح ({scheme or 'بدون نوع'}) — "
            f"المسموح: {', '.join(sorted(ALLOWED_SCHEMES))}"
        )
    if scheme in {"http", "https"} and not urlparse(url).netloc:
        raise ProfileError(f"{where}: رابط ناقص / missing host: {url}")
    return url


def load_profile(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ProfileError("الملف لازم يكون JSON object / profile must be a JSON object")
    name = str(data.get("name", "")).strip()
    if not name:
        raise ProfileError("حقل name مطلوب / 'name' is required")
    lang = str(data.get("lang", "ar")).strip().lower()
    if lang not in {"ar", "en"}:
        raise ProfileError("lang لازم ar أو en / lang must be 'ar' or 'en'")
    theme = str(data.get("theme", "midnight")).strip().lower()
    if theme not in THEMES:
        raise ProfileError(
            f"theme غير معروف: {theme} — المتاح: {', '.join(THEMES)}")
    avatar = str(data.get("avatar_url", "")).strip()
    if avatar:
        avatar = validate_url(avatar, "avatar_url")
        if urlparse(avatar).scheme not in {"http", "https"}:
            raise ProfileError("avatar_url لازم http/https")
    raw_links = data.get("links")
    if not isinstance(raw_links, list) or not raw_links:
        raise ProfileError("links لازم قائمة فيها رابط واحد على الأقل")
    links = []
    for i, item in enumerate(raw_links, 1):
        if not isinstance(item, dict):
            raise ProfileError(f"links[{i}] لازم يكون object")
        title = str(item.get("title", "")).strip()
        if not title:
            raise ProfileError(f"links[{i}]: title مطلوب")
        links.append({
            "title": title,
            "subtitle": str(item.get("subtitle", "")).strip(),
            "url": validate_url(str(item.get("url", "")), f"links[{i}]"),
            "featured": bool(item.get("featured", False)),
        })
    return {"name": name, "bio": str(data.get("bio", "")).strip(),
            "lang": lang, "theme": theme, "avatar_url": avatar, "links": links}


def initials(name: str) -> str:
    parts = [p for p in name.split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "?"


def render(profile: dict) -> str:
    t = THEMES[profile["theme"]]
    ar = profile["lang"] == "ar"
    direction = "rtl" if ar else "ltr"
    share_label = "شارك الصفحة" if ar else "Share this page"
    copied_label = "اتنسخ الرابط ✓" if ar else "Link copied ✓"
    esc = html.escape

    if profile["avatar_url"]:
        avatar_html = (f'<img class="avatar" src="{esc(profile["avatar_url"], quote=True)}" '
                       f'alt="{esc(profile["name"], quote=True)}">')
    else:
        avatar_html = f'<div class="avatar fallback">{esc(initials(profile["name"]))}</div>'

    cards = []
    for link in profile["links"]:
        cls = "link featured" if link["featured"] else "link"
        subtitle = (f'<span class="sub">{esc(link["subtitle"])}</span>'
                    if link["subtitle"] else "")
        cards.append(
            f'<a class="{cls}" href="{esc(link["url"], quote=True)}" '
            f'target="_blank" rel="noopener noreferrer">'
            f'<span class="title">{esc(link["title"])}</span>{subtitle}</a>'
        )

    bio_html = f'<p class="bio">{esc(profile["bio"])}</p>' if profile["bio"] else ""

    return f"""<!DOCTYPE html>
<html lang="{profile['lang']}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(profile['name'])}</title>
<meta name="description" content="{esc(profile['bio'], quote=True)}">
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, "Segoe UI", Tahoma, sans-serif;
         background: {t['bg']}; color: {t['text']};
         min-height: 100vh; display: flex; justify-content: center; }}
  main {{ width: min(520px, 100%); padding: 40px 20px 32px; text-align: center; }}
  .avatar {{ width: 96px; height: 96px; border-radius: 50%; object-fit: cover;
             border: 3px solid {t['accent']}; }}
  .fallback {{ display: inline-flex; align-items: center; justify-content: center;
               font-size: 34px; font-weight: 700; background: {t['card']};
               color: {t['accent']}; }}
  h1 {{ font-size: 26px; margin: 16px 0 6px; }}
  .bio {{ color: {t['muted']}; margin: 0 0 28px; line-height: 1.7; }}
  .link {{ display: block; background: {t['card']}; color: {t['text']};
           text-decoration: none; border: 1px solid {t['accent']}33;
           border-radius: 14px; padding: 15px 18px; margin: 0 0 12px;
           transition: transform .15s ease, border-color .15s ease; }}
  .link:hover, .link:focus {{ transform: translateY(-2px); border-color: {t['accent']}; }}
  .link.featured {{ background: {t['accent']}; color: #fff; font-weight: 700; }}
  .title {{ display: block; font-size: 17px; }}
  .sub {{ display: block; font-size: 13px; color: {t['muted']}; margin-top: 3px; }}
  .featured .sub {{ color: #ffffffcc; }}
  button {{ margin-top: 18px; background: none; color: {t['accent']};
            border: 1px solid {t['accent']}; border-radius: 999px;
            padding: 9px 22px; font-size: 15px; cursor: pointer; }}
</style>
</head>
<body>
<main>
  {avatar_html}
  <h1>{esc(profile['name'])}</h1>
  {bio_html}
  {''.join(cards)}
  <button id="share" type="button">{share_label}</button>
</main>
<script>
document.getElementById('share').addEventListener('click', async function () {{
  const data = {{ title: document.title, url: location.href }};
  if (navigator.share) {{ try {{ await navigator.share(data); }} catch (e) {{}} return; }}
  try {{
    await navigator.clipboard.writeText(location.href);
    this.textContent = {json.dumps(copied_label, ensure_ascii=False)};
  }} catch (e) {{ prompt('Copy:', location.href); }}
}});
</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build a standalone link-in-bio HTML page from a JSON profile.")
    parser.add_argument("profile", nargs="?", help="profile JSON file")
    parser.add_argument("-o", "--output", default="index.html",
                        help="output HTML file (default: index.html)")
    parser.add_argument("--theme", choices=sorted(THEMES),
                        help="override the theme from the JSON")
    parser.add_argument("--init", metavar="FILE",
                        help="write a starter profile JSON and exit")
    args = parser.parse_args(argv)

    if args.init:
        target = Path(args.init)
        if target.exists():
            print(f"الملف موجود أصلًا ومش هكتب فوقه: {target}", file=sys.stderr)
            return 1
        target.write_text(json.dumps(STARTER, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
        print(f"اتعمل ملف بداية: {target} — عدّله وبعدين شغّل الأداة عليه")
        return 0

    if not args.profile:
        parser.print_usage(sys.stderr)
        print("ادّي ملف البروفايل، أو استخدم --init لعمل ملف بداية", file=sys.stderr)
        return 2

    try:
        data = json.loads(Path(args.profile).read_text(encoding="utf-8"))
        profile = load_profile(data)
    except FileNotFoundError:
        print(f"الملف مش موجود: {args.profile}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"JSON مش سليم: {exc}", file=sys.stderr)
        return 1
    except ProfileError as exc:
        print(f"خطأ في البروفايل: {exc}", file=sys.stderr)
        return 1

    if args.theme:
        profile["theme"] = args.theme
    out = Path(args.output)
    out.write_text(render(profile), encoding="utf-8")
    print(f"اتعملت الصفحة: {out} ({len(profile['links'])} رابط، "
          f"ثيم {profile['theme']}) — ارفعها على أي استضافة ثابتة")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
