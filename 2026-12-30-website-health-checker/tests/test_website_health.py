"""Tests for website_health — run against a local HTTP server, no internet needed."""

import sys
import threading
import unittest
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import website_health as wh


class Handler(BaseHTTPRequestHandler):
    server_version = "TestServer/1.0"
    sys_version = ""

    def log_message(self, *args):
        pass

    def _reply(self):
        if self.path == "/ok":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"hello")
        elif self.path == "/redirect":
            self.send_response(302)
            self.send_header("Location", "/ok")
            self.end_headers()
        elif self.path == "/no-head":
            if self.command == "HEAD":
                self.send_response(405)
                self.end_headers()
            else:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"get works")
        else:
            self.send_response(404)
            self.end_headers()

    do_GET = _reply
    do_HEAD = _reply


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def check(self, path, **kwargs):
        return wh.check_one(wh.Target(name=path, url=self.base + path),
                            check_tls=False, **kwargs)

    def test_ok_site_is_up(self):
        r = self.check("/ok")
        self.assertTrue(r.ok)
        self.assertEqual(r.status, 200)
        self.assertEqual(r.server, "TestServer/1.0")
        self.assertIsNotNone(r.latency_ms)

    def test_404_is_down_but_answered(self):
        r = self.check("/missing")
        self.assertFalse(r.ok)
        self.assertEqual(r.status, 404)
        self.assertIsNone(r.error)
        self.assertEqual(r.attempts, 1)  # no retry when the server answered

    def test_redirect_followed(self):
        r = self.check("/redirect")
        self.assertTrue(r.ok)
        self.assertTrue(r.final_url.endswith("/ok"))

    def test_head_fallback_to_get(self):
        r = self.check("/no-head")
        self.assertTrue(r.ok)
        self.assertEqual(r.status, 200)

    def test_unreachable_retries_then_reports_error(self):
        r = wh.check_one(wh.Target("dead", "http://127.0.0.1:9/"),
                         timeout=1.0, retries=2, check_tls=False)
        self.assertFalse(r.ok)
        self.assertIsNotNone(r.error)
        self.assertEqual(r.attempts, 3)

    def test_slow_flag(self):
        r = self.check("/ok", slow_ms=-1)
        self.assertTrue(r.slow)


class ParseTest(unittest.TestCase):
    def test_parse_names_comments_and_dedup(self):
        targets = wh.parse_targets(
            "# my sites\n"
            "متجري | shop.example.com\n"
            "\n"
            "https://example.com\n"
            "https://example.com\n")
        self.assertEqual(len(targets), 2)
        self.assertEqual(targets[0].name, "متجري")
        self.assertEqual(targets[0].url, "https://shop.example.com")
        self.assertEqual(targets[1].name, "example.com")

    def test_invalid_url_rejected(self):
        with self.assertRaises(ValueError):
            wh.parse_targets("ftp://example.com")

    def test_classify(self):
        self.assertTrue(wh.classify(200, None))
        self.assertTrue(wh.classify(301, None))
        self.assertFalse(wh.classify(500, None))
        self.assertFalse(wh.classify(None, "timeout"))


class ReportTest(unittest.TestCase):
    def test_markdown_and_summary(self):
        results = [
            wh.Result("أ", "https://a.example", status=200, ok=True, latency_ms=120),
            wh.Result("ب", "https://b.example", status=503, ok=False,
                      latency_ms=300, tls_days_left=10, tls_warning=True),
        ]
        summary = wh.summarize(results)
        self.assertEqual(summary, {"total": 2, "up": 1, "down": 1,
                                   "slow": 0, "tls_warnings": 1})
        md = wh.render_markdown(results, when=datetime(2026, 12, 30, tzinfo=timezone.utc))
        self.assertIn("1/2 شغال", md)
        self.assertIn("https://a.example", md)
        self.assertIn("DOWN", md)


if __name__ == "__main__":
    unittest.main()
