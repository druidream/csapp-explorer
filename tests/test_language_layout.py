"""Language selects text, never product layout or graphic geometry."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
LANG_SELECTOR = re.compile(r":lang\s*\(|\[\s*lang\s*(?:[~|^$*]?=|\])", re.I)


class Graphics(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.graphics = []
        self.styles = []
        self.depth = 0
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag == "svg":
            self.depth += 1
        if self.depth:
            # Text and accessible descriptions may be localized; geometry,
            # visual roles and other attributes are common.
            self.graphics.append((tag, tuple(sorted((k, v) for k, v in attrs
                if k not in {"aria-label", "aria-description", "lang"}))))
        if tag == "style":
            self.styles.append("style-element")
        styles = [v for k, v in attrs if k == "style"]
        self.styles.extend(styles)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.depth:
            self.graphics.append(("/" + tag, ()))
        if tag == "svg":
            self.depth -= 1


class LanguageLayoutTests(unittest.TestCase):
    def test_no_locale_conditioned_css(self):
        for path in SITE.rglob("*.css"):
            with self.subTest(file=path.relative_to(SITE)):
                css = re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)
                self.assertIsNone(LANG_SELECTOR.search(css),
                    "Use shared design rules and common font fallback, not a locale selector.")

    def test_localized_markup_preserves_graphic_geometry_and_inline_styles(self):
        for path in SITE.rglob("*.html"):
            rel = path.relative_to(SITE)
            if rel.parts[0] == "ja":
                continue
            with self.subTest(page=rel):
                en = Graphics(path.read_text(encoding="utf-8"))
                ja = Graphics((SITE / "ja" / rel).read_text(encoding="utf-8"))
                self.assertEqual(en.graphics, ja.graphics)
                self.assertEqual(en.styles, ja.styles)


class Wordmark(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.inside = False
        self.anchors = []
        self.images = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("class") == "wordmark":
            self.inside = True
            self.anchors.append(attrs)
        if self.inside and tag == "img":
            self.images.append(attrs)

    def handle_endtag(self, tag):
        if tag == "a":
            self.inside = False


class LanguageIdentityTests(unittest.TestCase):
    def test_one_fixed_wordmark_asset_on_every_page(self):
        asset = SITE / "assets" / "wordmark.svg"
        svg = asset.read_text(encoding="utf-8")
        self.assertNotRegex(svg, r"<(?:text|style|script|foreignObject)\b")
        self.assertIn('viewBox="0 0 148.0625 24.375"', svg)
        for page in SITE.rglob("*.html"):
            source = page.read_text(encoding="utf-8")
            if 'http-equiv="refresh"' in source:
                continue
            with self.subTest(page=page.relative_to(SITE)):
                wordmark = Wordmark(source)
                self.assertEqual(len(wordmark.anchors), 1)
                self.assertIn("CSAPP Explorer", wordmark.anchors[0]["aria-label"])
                self.assertEqual(len(wordmark.images), 1)
                image = wordmark.images[0]
                self.assertEqual(image.get("class"), "wordmark-image")
                self.assertEqual(image.get("alt"), "CSAPP Explorer")
                self.assertEqual(image.get("lang"), "en")
                self.assertNotIn("style", image)
                self.assertNotIn("srcset", image)
                self.assertEqual((page.parent / image["src"]).resolve(), asset.resolve())

    def test_locale_input_is_private_to_text_translation_helper(self):
        locale_input = re.compile(
            r"document\.documentElement\.lang|navigator\.languages?\b|"
            r"document\.documentElement\.getAttribute\([\x22\x27]lang[\x22\x27]\)|\bjapanese\b"
        )
        for path in SITE.rglob("*.js"):
            text = path.read_text(encoding="utf-8")
            if path == SITE / "i18n.js":
                self.assertNotRegex(text, r"export\s+const\s+japanese")
                continue
            with self.subTest(file=path.relative_to(SITE)):
                self.assertIsNone(locale_input.search(text),
                    "Use the content translator; do not let locale select state or layout.")
