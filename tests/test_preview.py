from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import urlopen
import unittest
from unicodedata import name


class Document(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.references = []
        self.tags = []
        self.language = None
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        attrs = dict(attrs)
        if tag == "html":
            self.language = attrs.get("lang")
        if tag in {"a", "link"}:
            self.references.append(attrs["href"])


class PreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "site"
        handler = partial(SimpleHTTPRequestHandler, directory=root)
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_port}/"
        cls.worker = Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.worker.join()
        cls.server.server_close()

    def get(self, route):
        with urlopen(urljoin(self.base, route), timeout=3) as response:
            self.assertEqual(response.status, 200)
            return response.read().decode("utf-8")

    def test_catalog_links_to_candidate(self):
        home = self.get("/")
        self.assertIn("<title>CSAPP Lab</title>", home)
        self.assertIn("labs/cache/", Document(home).references)

    def test_candidate_identifies_provenance_and_status(self):
        lab = self.get("/labs/cache/")
        self.assertIn("The browser simulator is not available yet", lab)
        self.assertIn("View the Python reference results", lab)
        self.assertIn("3,584 hits and 512 misses", lab)
        self.assertIn("0 hits and 4,096 misses", lab)
        self.assertIn("details", Document(lab).tags)

    def test_public_pages_declare_english_and_contain_no_cjk_copy(self):
        site = Path(__file__).resolve().parents[1] / "site"
        for page in sorted(site.rglob("*.html")):
            with self.subTest(page=page.relative_to(site)):
                html = page.read_text(encoding="utf-8")
                self.assertEqual(Document(html).language, "en")
                self.assertFalse(
                    any(name(c, "").startswith(("CJK ", "HIRAGANA ", "KATAKANA ", "HANGUL "))
                        for c in html),
                    "Keep titles, controls, instructions, errors and accessibility text in English",
                )

    def test_page_links_and_stylesheets_resolve(self):
        for route in ("/", "/labs/cache/"):
            for ref in Document(self.get(route)).references:
                with self.subTest(route=route, ref=ref):
                    self.get(urljoin(urljoin(self.base, route), ref))

    def test_unregistered_lab_returns_404(self):
        with self.assertRaises(HTTPError) as caught:
            self.get("/labs/not-registered/")
        self.assertEqual(caught.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
