#!/usr/bin/env python3
"""Website health checker — فاحص صحة المواقع.

Checks a list of websites you own or manage: HTTP status, response time,
final URL after redirects, and TLS certificate expiry for HTTPS sites.
Pure standard library — no dependencies, no API keys.

Usage:
    python3 website_health.py https://example.com
    python3 website_health.py --file examples/sites.txt --markdown report.md --json report.json
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

USER_AGENT = "website-health-checker/1.0 (+https://github.com/asbahmed96-hash)"


@dataclass
class Target:
    name: str
    url: str


@dataclass
class Result:
    name: str
    url: str
    status: int | None = None
    ok: bool = False
    slow: bool = False
    latency_ms: int | None = None
    final_url: str | None = None
    server: str | None = None
    tls_days_left: int | None = None
    tls_warning: bool = False
    error: str | None = None
    attempts: int = 0


def normalize_url(raw: str) -> str:
    """Add https:// when the scheme is missing; reject non-http(s)."""
    raw = raw.strip()
    if "://" not in raw:
        raw = "https://" + raw
    parsed = urlparse(raw)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"رابط غير صالح / invalid URL: {raw!r}")
    return raw


def parse_targets(text: str) -> list[Target]:
    """Parse lines of `URL` or `Name | URL`. Blank lines and # comments are skipped."""
    targets: list[Target] = []
    seen: set[str] = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "|" in line:
            name, _, url = line.partition("|")
            name, url = name.strip(), url.strip()
        else:
            name, url = "", line
        url = normalize_url(url)
        if url in seen:
            continue
        seen.add(url)
        targets.append(Target(name=name or urlparse(url).netloc, url=url))
    return targets


def classify(status: int | None, error: str | None) -> bool:
    """A site is up when it answers with a 2xx or 3xx status and no error."""
    return error is None and status is not None and 200 <= status < 400


def _connect(hostname: str, port: int, timeout: float) -> socket.socket:
    """Open a TCP connection, tunnelling through HTTPS_PROXY when one is set."""
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if not proxy:
        return socket.create_connection((hostname, port), timeout=timeout)
    parsed = urlparse(proxy if "://" in proxy else "http://" + proxy)
    sock = socket.create_connection(
        (parsed.hostname, parsed.port or 8080), timeout=timeout)
    sock.sendall(f"CONNECT {hostname}:{port} HTTP/1.1\r\n"
                 f"Host: {hostname}:{port}\r\n\r\n".encode())
    response = b""
    while b"\r\n\r\n" not in response:
        chunk = sock.recv(4096)
        if not chunk:
            break
        response += chunk
    if b" 200" not in response.split(b"\r\n", 1)[0]:
        sock.close()
        raise OSError("proxy CONNECT failed")
    return sock


def tls_days_left(hostname: str, port: int = 443, timeout: float = 5.0,
                  now: datetime | None = None) -> int | None:
    """Days until the TLS certificate expires, or None if it cannot be read."""
    context = ssl.create_default_context()
    try:
        with _connect(hostname, port, timeout) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as tls:
                cert = tls.getpeercert()
    except (OSError, ssl.SSLError):
        return None
    not_after = cert.get("notAfter")
    if not not_after:
        return None
    expires = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(
        tzinfo=timezone.utc)
    current = now or datetime.now(timezone.utc)
    return (expires - current).days


def _request(url: str, method: str, timeout: float):
    request = urllib.request.Request(url, method=method,
                                     headers={"User-Agent": USER_AGENT})
    return urllib.request.urlopen(request, timeout=timeout)


def check_one(target: Target, timeout: float = 10.0, retries: int = 1,
              slow_ms: int = 2000, check_tls: bool = True) -> Result:
    result = Result(name=target.name, url=target.url)
    last_error: str | None = None
    for attempt in range(1, retries + 2):
        result.attempts = attempt
        started = time.perf_counter()
        try:
            try:
                response = _request(target.url, "HEAD", timeout)
            except urllib.error.HTTPError as exc:
                if exc.code in (405, 501):  # HEAD not supported — retry with GET
                    response = _request(target.url, "GET", timeout)
                else:
                    raise
            with response:
                result.status = response.status
                result.final_url = response.geturl()
                server = response.headers.get("Server")
                result.server = server.strip() if server else None
            last_error = None
            break
        except urllib.error.HTTPError as exc:
            result.status = exc.code
            result.final_url = exc.geturl()
            last_error = None  # the server answered — that is a result, not a retry reason
            break
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = str(getattr(exc, "reason", exc))
        finally:
            result.latency_ms = round((time.perf_counter() - started) * 1000)
    result.error = last_error
    result.ok = classify(result.status, result.error)
    result.slow = bool(result.ok and result.latency_ms is not None
                       and result.latency_ms > slow_ms)
    parsed = urlparse(target.url)
    if check_tls and parsed.scheme == "https" and parsed.hostname:
        result.tls_days_left = tls_days_left(
            parsed.hostname, parsed.port or 443, timeout=min(timeout, 5.0))
        result.tls_warning = (result.tls_days_left is not None
                              and result.tls_days_left < 30)
    return result


def summarize(results: list[Result]) -> dict:
    return {
        "total": len(results),
        "up": sum(1 for r in results if r.ok),
        "down": sum(1 for r in results if not r.ok),
        "slow": sum(1 for r in results if r.slow),
        "tls_warnings": sum(1 for r in results if r.tls_warning),
    }


def _mark(result: Result) -> str:
    if not result.ok:
        return "❌ واقع / DOWN"
    if result.slow:
        return "🐢 شغال بس بطيء / SLOW"
    return "✅ شغال / UP"


def render_markdown(results: list[Result], when: datetime | None = None) -> str:
    stamp = (when or datetime.now(timezone.utc)).strftime("%Y-%m-%d %H:%M UTC")
    summary = summarize(results)
    lines = [
        "# تقرير صحة المواقع / Website Health Report",
        "",
        f"اتعمل في / Generated: {stamp}",
        "",
        f"**{summary['up']}/{summary['total']} شغال** · "
        f"{summary['down']} واقع · {summary['slow']} بطيء · "
        f"{summary['tls_warnings']} تحذير شهادة SSL",
        "",
        "| الموقع / Site | الحالة / Status | الكود | الرد (ms) | SSL (يوم) | ملحوظة |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        note = r.error or ("شهادة قربت تخلص!" if r.tls_warning else "")
        if r.final_url and r.final_url != r.url:
            note = (note + f" → {r.final_url}").strip()
        lines.append(
            f"| [{r.name}]({r.url}) | {_mark(r)} | {r.status or '—'} | "
            f"{r.latency_ms if r.latency_ms is not None else '—'} | "
            f"{r.tls_days_left if r.tls_days_left is not None else '—'} | {note} |")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="افحص مواقعك: الحالة وسرعة الرد وشهادة SSL / "
                    "Check your websites: status, latency, TLS expiry")
    parser.add_argument("urls", nargs="*", help="روابط المواقع / website URLs")
    parser.add_argument("--file", help="ملف فيه رابط في كل سطر (أو: الاسم | الرابط)")
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--retries", type=int, default=1,
                        help="محاولات إضافية عند فشل الاتصال (الافتراضي 1)")
    parser.add_argument("--slow-ms", type=int, default=2000,
                        help="الرد الأبطأ من كده يعتبر بطيء (الافتراضي 2000ms)")
    parser.add_argument("--no-tls", action="store_true", help="تخطي فحص شهادة SSL")
    parser.add_argument("--json", dest="json_path", help="احفظ النتيجة JSON هنا")
    parser.add_argument("--markdown", dest="md_path", help="احفظ تقرير Markdown هنا")
    args = parser.parse_args(argv)

    text = "\n".join(args.urls)
    if args.file:
        text += "\n" + Path(args.file).read_text(encoding="utf-8")
    try:
        targets = parse_targets(text)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2
    if not targets:
        parser.print_usage(sys.stderr)
        print("مفيش روابط / no URLs given", file=sys.stderr)
        return 2

    results = [check_one(t, timeout=args.timeout, retries=args.retries,
                         slow_ms=args.slow_ms, check_tls=not args.no_tls)
               for t in targets]
    for r in results:
        extra = f" — {r.error}" if r.error else ""
        tls = (f" — SSL فاضل {r.tls_days_left} يوم"
               if r.tls_days_left is not None else "")
        print(f"{_mark(r)}  {r.name}  [{r.status or '—'}]  "
              f"{r.latency_ms}ms{tls}{extra}")
    summary = summarize(results)
    print(f"\n{summary['up']}/{summary['total']} شغال / up")

    if args.json_path:
        payload = {"summary": summary, "results": [asdict(r) for r in results]}
        Path(args.json_path).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.md_path:
        Path(args.md_path).write_text(render_markdown(results), encoding="utf-8")
    return 0 if summary["down"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
