import unittest
from pathlib import Path
from localize import run, SITE
import re


class LocalizationTests(unittest.TestCase):
    def test_checked_in_mirror_is_reproducible(self):
        self.assertEqual(run(),set())

    def test_edition_mirrors_share_assets_and_keep_inline_code(self):
        for local in (SITE/"ja").rglob("index.html"):
            with self.subTest(local=local.relative_to(SITE)):
                rel=local.relative_to(SITE/"ja")
                en=(SITE/rel).read_text()
                ja=local.read_text()
                code=lambda src: sorted(re.findall(r"<code(?:\s[^>]*)?>(.*?)</code>",src,re.S))
                self.assertEqual(code(en),code(ja))
        self.assertEqual(sorted(p.suffix for p in (SITE/"ja").rglob("*") if p.is_file()),[".html"]*9)
