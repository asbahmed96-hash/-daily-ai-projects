#!/usr/bin/env python3
"""quiz-from-pdf: turn a lecture PDF (or text file) into a ready quiz.

Generates multiple-choice, true/false and essay questions with an answer
key, using a free AI provider. Default is Groq (free API key, about
1,000 requests/day); Pollinations and OpenRouter are also supported.

Examples:
    export GROQ_API_KEY=your_free_key   # from console.groq.com
    python3 quiz_from_pdf.py lecture.pdf
    python3 quiz_from_pdf.py lecture.pdf --questions 15 --lang ar --out quiz.md
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

MAX_CHARS = 12000  # keep prompts small enough for free-tier models


def read_input(path: str) -> str:
    """Return the text of a .txt file or a .pdf file (via pypdf)."""
    if path.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError:
            sys.exit("PDF support needs pypdf:  pip install pypdf")
        reader = PdfReader(path)
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
    else:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
    text = text.strip()
    if len(text) < 200:
        sys.exit("Input text is too short to build a quiz from.")
    return text[:MAX_CHARS]


def build_prompt(text: str, questions: int, lang: str) -> str:
    language = "Arabic" if lang == "ar" else "English"
    mcq = max(1, questions // 2)
    tf = max(1, questions // 3)
    essay = max(1, questions - mcq - tf)
    return (
        f"You are a teacher. From the lecture text below, write a quiz in {language} "
        f"with exactly {mcq} multiple-choice questions (4 options each), "
        f"{tf} true/false questions, and {essay} short essay questions. "
        "Base every question only on the lecture text. "
        "Format as Markdown with three sections, number every question, "
        "and put a full answer key at the end under '## Answer Key' "
        "(for essay questions give a short model answer).\n\n"
        f"LECTURE TEXT:\n{text}"
    )


def ask_pollinations(prompt: str) -> str:
    """Free text API, no key. Rate limit: about 1 request / 45s per IP."""
    payload = json.dumps({
        "model": "openai",
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        "https://text.pollinations.ai/",
        data=payload,
        headers={"Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        body = resp.read().decode("utf-8", errors="ignore")
    try:
        return json.loads(body)["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        return body  # endpoint sometimes replies with plain text


def ask_openai_compatible(prompt: str, base_url: str, api_key: str, model: str) -> str:
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 3000,
    }).encode()
    req = urllib.request.Request(
        base_url + "/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "quiz-from-pdf",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    return data["choices"][0]["message"]["content"]


def generate(prompt: str, provider: str) -> str:
    if provider == "pollinations":
        return ask_pollinations(prompt)
    if provider == "groq":
        key = os.environ.get("GROQ_API_KEY")
        if not key:
            sys.exit("Set GROQ_API_KEY first (free key from console.groq.com).")
        return ask_openai_compatible(
            prompt, "https://api.groq.com/openai/v1", key,
            os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b"))
    if provider == "openrouter":
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            sys.exit("Set OPENROUTER_API_KEY first (free key from openrouter.ai).")
        return ask_openai_compatible(
            prompt, "https://openrouter.ai/api/v1", key,
            os.environ.get("OPENROUTER_MODEL", "openrouter/free"))
    sys.exit(f"Unknown provider: {provider}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="Lecture file: .pdf or .txt")
    parser.add_argument("--questions", type=int, default=15,
                        help="Total questions (default: 15)")
    parser.add_argument("--lang", choices=["ar", "en"], default="en",
                        help="Quiz language (default: en)")
    parser.add_argument("--provider",
                        choices=["pollinations", "groq", "openrouter"],
                        default="groq",
                        help="AI provider (default: groq, free key)")
    parser.add_argument("--out", help="Save the quiz to this Markdown file")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print the prompt instead of calling the AI")
    args = parser.parse_args()

    text = read_input(args.input)
    prompt = build_prompt(text, args.questions, args.lang)

    if args.dry_run:
        print(prompt)
        return

    try:
        quiz = generate(prompt, args.provider)
    except (urllib.error.URLError, TimeoutError) as exc:
        sys.exit(f"AI request failed ({exc}). Try again, or use another provider.")

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(quiz + "\n")
        print(f"Saved to {args.out}")
    else:
        print(quiz)


if __name__ == "__main__":
    main()
