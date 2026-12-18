import re
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
import unittest
from unicodedata import name


class Document(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.references = []
        self.tags = []
        self.language = None
        self.lecture_numbers = []
        self.ids = set()
        self.pairs = {}
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "hreflang" in attrs:
            self.pairs[attrs["hreflang"]] = attrs["href"]
        if tag == "html":
            self.language = attrs.get("lang")
        if tag in {"a", "link"}:
            self.references.append(attrs["href"])
        if tag == "script" and "src" in attrs:
            self.references.append(attrs["src"])
        if "data-lecture" in attrs:
            self.lecture_numbers.append(int(attrs["data-lecture"]))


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
        self.assertIn("<title>CSAPP Explorer</title>", home)
        self.assertIn("explorations/cache/", Document(home).references)

    def test_cache_model_provenance_and_legacy_route(self):
        lab = self.get("/explorations/cache/")
        self.assertIn("modeled cache", lab)
        self.assertIn("no writes, prefetching, other cache levels, or cycle timings", lab)
        self.assertIn("explorer.js", Document(lab).references)
        redirect = self.get("/labs/cache/")
        self.assertIn("../../explorations/cache/", Document(redirect).references)
        self.assertNotIn("Experiment Preview", redirect)

    def test_public_pages_declare_their_edition(self):
        import re
        site = Path(__file__).resolve().parents[1] / "site"
        for page in sorted(site.rglob("*.html")):
            relative = page.relative_to(site)
            with self.subTest(page=relative):
                source = page.read_text(encoding="utf-8")
                edition = "ja" if relative.parts[0] == "ja" else "en"
                self.assertEqual(Document(source).language, edition)
                if edition == "en":
                    # Only the language switch may contain Japanese text.
                    source = re.sub(r'<span class="languages"[^>]*>.*?</a></span>', "", source)
                has_cjk = any(name(c, "").startswith(("CJK ", "HIRAGANA ", "KATAKANA ")) for c in source)
                self.assertEqual(has_cjk, edition == "ja")

    def test_page_links_stylesheets_and_language_pairs(self):
        suffixes = ("", "lectures/", "labs/cache/", "explorations/integer/",
                    "explorations/floating-point/", "explorations/stack-frame/",
                    "explorations/memory-layout/", "explorations/control-flow/", "explorations/cache/")
        for root,language in (("/", "en"), ("/ja/", "ja")):
            for suffix in suffixes:
                route = root + suffix
                source = self.get(route)
                doc = Document(source)
                url = urljoin(self.base, route)
                canonical = re.findall(r'<link rel="canonical" href="([^"]+)">', source)
                if suffix != "labs/cache/":
                    live_url = "https://druidream.github.io/csapp-explorer/" + route.lstrip("/")
                    self.assertEqual(canonical, [live_url])
                    self.assertIn(f'<meta property="og:url" content="{live_url}">', source)
                    self.assertIn('<meta property="og:site_name" content="CSAPP Explorer">', source)
                    target = ("ja", "/ja/") if root == "/" else ("en", "/")
                    self.assertEqual(set(doc.pairs), {target[0]})
                    self.assertEqual(urlsplit(urljoin(url, doc.pairs[target[0]])).path, target[1]+suffix)
                    nav = source.split('<nav class="nav"',1)[1].split("</nav>",1)[0]
                    nav_refs = Document('<nav'+nav).references
                    self.assertEqual(len(nav_refs), 3)
                    self.assertNotIn("explorations/", nav_refs[0] + nav_refs[1])
                    self.assertEqual(Document(self.get(target[1]+suffix)).language, target[0])
                else:
                    self.assertIn("explorations/cache/", doc.references[0])
                    self.assertEqual(canonical, ["../../explorations/cache/"])
                for ref in doc.references:
                    if ref in canonical and suffix != "labs/cache/":
                        continue
                    if urlsplit(ref).netloc:
                        parsed = urlsplit(ref)
                        self.assertEqual(parsed.scheme, "https")
                        self.assertIn(parsed.hostname, {"www.cs.cmu.edu", "www.open-std.org", "standards.ieee.org", "refspecs.linuxfoundation.org"})
                        continue
                    self.assertFalse(ref.startswith("/"), "Use Pages-project-relative assets and links")
                    with self.subTest(route=route, ref=ref):
                        full=urljoin(url,ref)
                        body=self.get(full)
                        fragment=urlsplit(full).fragment
                        if fragment:
                            self.assertIn(fragment,Document(body).ids)
        self.assertEqual(Document(self.get("/ja/lectures/")).lecture_numbers,list(range(1,28)))

    def test_all_lectures_in_order_without_javascript(self):
        page = self.get("/lectures/")
        self.assertEqual(Document(page).lecture_numbers, list(range(1, 28)))
        self.assertIn("Cache Memories", page)
        self.assertEqual(Document(page).references.count("../explorations/cache/"), 2)

    def test_visual_foundation_has_no_lecture_one_experiment(self):
        self.assertFalse((Path(__file__).resolve().parents[1] /
                          "site" / "labs" / "lecture-1").exists())
        self.assertNotIn("../labs/lecture-1", Document(self.get("/lectures/")).references)

    def test_explorations_are_discoverable_from_home_and_related_lectures(self):
        self.assertIn("explorations/integer/", Document(self.get("/")).references)
        self.assertIn("explorations/floating-point/", Document(self.get("/")).references)
        lectures = Document(self.get("/lectures/")).references
        self.assertEqual(lectures.count("../explorations/integer/"), 2)
        self.assertEqual(lectures.count("../explorations/floating-point/"), 1)
        self.assertIn("../../lectures/#lecture-04", Document(self.get("/explorations/floating-point/")).references)
        page = self.get("/explorations/integer/")
        self.assertIn("Integer Representation Explorer", page)
        self.assertIn("undefined behavior", page)
        refs = Document(page).references
        self.assertIn("../../lectures/#lecture-02", refs)
        self.assertIn("../../lectures/#lecture-03", refs)
        self.assertIn("model.js", self.get("/explorations/integer/explorer.js"))
        self.assertIn("function interpret", self.get("/explorations/integer/model.js"))

    def test_lecture_sources_are_next_to_exploration_titles(self):
        home = self.get("/")
        for fragment, name in [
            ("lecture-02", "Bits, Bytes, and Ints: Part 1"),
            ("lecture-03", "Bits, Bytes, and Ints: Part 2"),
            ("lecture-04", "Floating Point"),
            ("lecture-07", "Machine Programming: Procedures"),
            ("lecture-08", "Machine Programming: Data"),
            ("lecture-06", "Machine Programming: Control"),
            ("lecture-11", "The Memory Hierarchy"),
            ("lecture-12", "Cache Memories"),
        ]:
            self.assertIn("lectures/#"+fragment, Document(home).references)
            self.assertIn(name, home)
        for slug, ids in [("integer",[2,3]),("floating-point",[4]),("stack-frame",[7]),("memory-layout",[8]),("control-flow",[6]),("cache",[11,12])]:
            page = self.get("/explorations/"+slug+"/")
            header = page.split('<header class="title-band">',1)[1].split("</header>",1)[0]
            self.assertIn('aria-label="Lecture sources"',header)
            self.assertEqual(page.count('aria-label="Lecture sources"'),1)
            self.assertNotIn('class="related-lectures"',page)
            for n in ids:
                self.assertIn(f"../../lectures/#lecture-{n:02d}",Document(header).references)
        lectures = self.get("/lectures/")
        self.assertIn('id="lecture-07"',lectures)
        self.assertIn("../explorations/stack-frame/",Document(lectures).references)

    def test_home_exploration_links_use_short_distinct_labels(self):
        home = self.get("/")
        for slug, title in (("integer","Integer Representation"), ("floating-point","Floating Point"),
                            ("stack-frame","Stack Frame"), ("memory-layout","Memory Layout"), ("control-flow","Control Flow"), ("cache","Cache")):
            self.assertIn(f'href="explorations/{slug}/" aria-label="Explore {title}">Explore ', home)
        self.assertIn("../explorations/memory-layout/", Document(self.get("/lectures/")).references)

    def test_unregistered_lab_returns_404(self):
        with self.assertRaises(HTTPError) as caught:
            self.get("/labs/not-registered/")
        self.assertEqual(caught.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
