"""Tests for the minimal URL Shortener."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app import create_app


class UrlShortenerTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(Path(self.temp_dir.name) / "test.db")
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_shorten_redirect_and_click_count(self) -> None:
        res = self.client.post("/api/shorten", json={"url": "https://example.com"})
        self.assertEqual(res.status_code, 201)
        code = res.get_json()["short_code"]
        self.assertEqual(len(code), 6)

        redir = self.client.get(f"/{code}", follow_redirects=False)
        self.assertEqual(redir.status_code, 302)
        self.assertEqual(redir.headers["Location"], "https://example.com")

        links = self.client.get("/api/links").get_json()["links"]
        self.assertEqual(links[0]["short_code"], code)
        self.assertEqual(links[0]["clicks"], 1)

    def test_auto_adds_https(self) -> None:
        res = self.client.post("/api/shorten", json={"url": "python.org"})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.get_json()["original_url"], "https://python.org")

    def test_rejects_invalid_urls(self) -> None:
        for bad in ("", "javascript:alert(1)", "not a url"):
            res = self.client.post("/api/shorten", json={"url": bad})
            self.assertEqual(res.status_code, 400)

    def test_missing_code_returns_404(self) -> None:
        res = self.client.get("/unknown")
        self.assertEqual(res.status_code, 404)


if __name__ == "__main__":
    unittest.main()
