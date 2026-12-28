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
