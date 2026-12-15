#!/usr/bin/env python3
"""Arabic Text Toolkit — أدوات نص عربي بسيطة وشغالة من غير أي مكتبات خارجية.

Clean Arabic text, convert digits, get stats/keywords, and make URL slugs.
Pure Python standard library. Usable as a CLI or imported as a library.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

# --- Character tables -------------------------------------------------------

# Tashkeel / diacritics: fathatan..sukun, superscript alef, and Quranic marks.
_DIACRITICS = re.compile(r"[\u064b-\u0652\u0670\u06d6-\u06ed]")
_TATWEEL = "\u0640"  # ـ kashida used for stretching words

_ALEF_FORMS = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"}
_YA_FORMS = {"ى": "ي", "ئ": "ي"}
_TEH_MARBUTA = {"ة": "ه"}

_ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
_WESTERN = "0123456789"
_TO_WESTERN = str.maketrans(_ARABIC_INDIC, _WESTERN)
_TO_ARABIC_INDIC = str.maketrans(_WESTERN, _ARABIC_INDIC)

# Small built-in stopword list (Arabic + English) for keyword extraction.
STOPWORDS = {
    "في", "من", "إلى", "الى", "الي", "على", "علي", "عن", "أن", "ان", "إن", "ما", "لا",
    "لم", "لن", "هو", "هي", "كان", "كانت", "يكون", "هذا", "هذه", "ذلك",
    "التي", "الذي", "مع", "بعد", "قبل", "عند", "لدى", "بين", "غير", "أي",
    "كل", "أيضا", "ايضا", "قد", "لقد", "تم", "يتم", "كون", "ذو", "ذات",
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "are", "was",
    "for", "on", "with", "as", "by", "at", "it", "this", "that", "be",
}

# Arabic letter -> Latin approximation, for building URL slugs.
_TRANSLITERATION = {
    "ا": "a", "ب": "b", "ت": "t", "ث": "th", "ج": "j", "ح": "h", "خ": "kh",
    "د": "d", "ذ": "dh", "ر": "r", "ز": "z", "س": "s", "ش": "sh", "ص": "s",
    "ض": "d", "ط": "t", "ظ": "z", "ع": "a", "غ": "gh", "ف": "f", "ق": "q",
    "ك": "k", "ل": "l", "م": "m", "ن": "n", "ه": "h", "و": "w", "ي": "y",
    "ة": "a", "ى": "a", "ؤ": "w", "ئ": "y", "ء": "", "أ": "a", "إ": "i",
    "آ": "a", "ٱ": "a", "پ": "p", "چ": "ch", "گ": "g", "ڤ": "v",
}

_WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)
_SENTENCE_RE = re.compile(r"[^.!؟?…\n]+[.!؟?…]*")
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_URL_RE = re.compile(r"https?://[^\s<>\"']+|www\.[^\s<>\"']+")
_HASHTAG_RE = re.compile(r"#\w+", re.UNICODE)
_MENTION_RE = re.compile(r"(?<![\w.])@\w+", re.UNICODE)


# --- Core functions ---------------------------------------------------------

def remove_diacritics(text: str) -> str:
    """Remove Arabic diacritics (tashkeel) from text."""
    return _DIACRITICS.sub("", text)


def normalize(
    text: str,
    *,
    diacritics: bool = True,
    tatweel: bool = True,
    alef: bool = True,
    ya: bool = True,
    teh_marbuta: bool = False,
    collapse_spaces: bool = True,
) -> str:
    """Normalize Arabic text so search/comparison works reliably.

    By default: strip diacritics and tatweel, unify alef and ya forms,
    and collapse repeated whitespace. Teh marbuta -> heh is opt-in because
    it changes meaning in some words.
    """
    if diacritics:
        text = remove_diacritics(text)
    if tatweel:
        text = text.replace(_TATWEEL, "")
    table: dict[str, str] = {}
    if alef:
        table.update(_ALEF_FORMS)
    if ya:
        table.update(_YA_FORMS)
    if teh_marbuta:
        table.update(_TEH_MARBUTA)
    if table:
        text = text.translate(str.maketrans(table))
    if collapse_spaces:
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


def convert_digits(text: str, to: str = "western") -> str:
    """Convert digits: to='western' (٠١٢ -> 012) or to='arabic' (012 -> ٠١٢)."""
    if to == "western":
        return text.translate(_TO_WESTERN)
    if to == "arabic":
        return text.translate(_TO_ARABIC_INDIC)
    raise ValueError("to must be 'western' or 'arabic'")


def words(text: str) -> list[str]:
    """All letter-words in the text (digits and punctuation excluded)."""
    return _WORD_RE.findall(text)


def keywords(text: str, top: int = 10) -> list[tuple[str, int]]:
    """Most frequent meaningful words, after normalization, minus stopwords."""
    cleaned = _URL_RE.sub(" ", _EMAIL_RE.sub(" ", text))
    cleaned = normalize(cleaned).lower()
    counts = Counter()
    for w in words(cleaned):
        # "والذكاء" should count with "الذكاء" (leading conjunction + article).
        if w.startswith("وال") and len(w) > 5:
            w = w[1:]
        if len(w) > 2 and w not in STOPWORDS:
            counts[w] += 1
    return counts.most_common(top)


def stats(text: str, words_per_minute: int = 200) -> dict:
    """Word/character/sentence counts and estimated reading time."""
    prose = _URL_RE.sub(" ", _EMAIL_RE.sub(" ", text))
    word_list = words(prose)
    sentences = [s for s in _SENTENCE_RE.findall(prose) if s.strip()]
    word_count = len(word_list)
    return {
        "characters": len(text),
        "characters_no_spaces": len(re.sub(r"\s", "", text)),
        "words": word_count,
        "sentences": len(sentences),
        "avg_words_per_sentence": (
            round(word_count / len(sentences), 1) if sentences else 0.0
        ),
        "avg_word_length": (
            round(sum(len(w) for w in word_list) / word_count, 1)
            if word_count
            else 0.0
        ),
        "reading_minutes": round(word_count / words_per_minute, 2)
        if words_per_minute > 0
        else 0.0,
    }


def slugify(text: str) -> str:
    """Turn an Arabic (or mixed) title into a Latin URL slug.

    Example: "تعلم الذكاء الاصطناعي" -> "talm-aldhka-alastnaay"
    (an approximation for URLs, not a linguistic transliteration).
    """
    text = normalize(text).lower()
    out: list[str] = []
    for ch in text:
        if ch in _TRANSLITERATION:
            out.append(_TRANSLITERATION[ch])
        elif ch.isascii() and (ch.isalnum()):
            out.append(ch)
        else:
            out.append("-")
    slug = re.sub(r"-+", "-", "".join(out)).strip("-")
    return slug


def extract(text: str) -> dict[str, list[str]]:
    """Pull emails, URLs, hashtags, and mentions out of a text."""
    return {
        "emails": _EMAIL_RE.findall(text),
        "urls": _URL_RE.findall(text),
        "hashtags": _HASHTAG_RE.findall(text),
        "mentions": _MENTION_RE.findall(text),
    }


# --- CLI --------------------------------------------------------------------

def _read_input(path: str | None) -> str:
    if path and path != "-":
        return Path(path).read_text(encoding="utf-8")
    if sys.stdin.isatty():
        raise SystemExit("ادّي ملف أو ابعت النص من stdin — give a file or pipe text in.")
    return sys.stdin.read()


def _write_output(text: str, path: str | None) -> None:
    if path:
        Path(path).write_text(text, encoding="utf-8")
    else:
        print(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="arabic_text.py",
        description="Arabic Text Toolkit — أدوات نص عربي (تنضيف، أرقام، إحصائيات، كلمات مفتاحية، slug)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_clean = sub.add_parser("clean", help="تنضيف وتوحيد النص العربي")
    p_clean.add_argument("file", nargs="?", help="ملف نصي (أو - للقراءة من stdin)")
    p_clean.add_argument("-o", "--output", help="ملف الإخراج")
    p_clean.add_argument("--teh-marbuta", action="store_true",
                         help="حوّل ة إلى ه كمان")
    p_clean.add_argument("--keep-diacritics", action="store_true",
                         help="سيب التشكيل زي ما هو")

    p_digits = sub.add_parser("digits", help="تحويل الأرقام عربي/غربي")
    p_digits.add_argument("file", nargs="?")
    p_digits.add_argument("--to", choices=["western", "arabic"], default="western")
    p_digits.add_argument("-o", "--output")

    for name, help_text in [
        ("stats", "إحصائيات النص ووقت القراءة"),
        ("keywords", "أكتر كلمات مكررة (كلمات مفتاحية)"),
        ("extract", "استخراج إيميلات وروابط وهاشتاجات"),
    ]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument("file", nargs="?")
        if name == "keywords":
            p.add_argument("--top", type=int, default=10)

    p_slug = sub.add_parser("slug", help="تحويل عنوان عربي لـ URL slug")
    p_slug.add_argument("title", help="العنوان، مثال: \"تعلم بايثون من الصفر\"")

    args = parser.parse_args(argv)

    if args.command == "slug":
        print(slugify(args.title))
        return 0

    text = _read_input(args.file)

    if args.command == "clean":
        result = normalize(
            text,
            diacritics=not args.keep_diacritics,
            teh_marbuta=args.teh_marbuta,
        )
        _write_output(result, args.output)
    elif args.command == "digits":
        _write_output(convert_digits(text, to=args.to), args.output)
    elif args.command == "stats":
        print(json.dumps(stats(text), ensure_ascii=False, indent=2))
    elif args.command == "keywords":
        for word, count in keywords(text, top=args.top):
            print(f"{word}\t{count}")
    elif args.command == "extract":
        print(json.dumps(extract(text), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
