import json
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "docs" / "design-language" / "extraction-01" / "scripts"
DATA = ROOT / "docs" / "design-language" / "extraction-01" / "data"
sys.path.insert(0, str(SCRIPT_DIR))

from ooxml import Theme, parse_color_element, rgb_to_hex  # noqa: E402


A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


def color_node(xml: str) -> ET.Element:
    return ET.fromstring(xml)


class DesignLanguageExtractionTests(unittest.TestCase):
    def test_srgb_and_scheme_resolution(self):
        theme_xml = f"""
        <a:theme xmlns:a="{A_NS}" name="t">
          <a:themeElements>
            <a:clrScheme name="c">
              <a:dk1><a:srgbClr val="000000"/></a:dk1>
              <a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>
              <a:accent1><a:srgbClr val="990000"/></a:accent1>
              <a:hlink><a:srgbClr val="009999"/></a:hlink>
            </a:clrScheme>
            <a:fontScheme name="f">
              <a:majorFont><a:latin typeface="Calibri Bold"/></a:majorFont>
              <a:minorFont><a:latin typeface="Calibri Bold"/></a:minorFont>
            </a:fontScheme>
          </a:themeElements>
        </a:theme>
        """
        theme = Theme("theme.xml", ET.fromstring(theme_xml))
        self.assertEqual(theme.colors["accent1"], "990000")
        self.assertEqual(theme.resolve_typeface("+mn-lt"), "Calibri Bold")
        scheme = color_node(f'<a:schemeClr xmlns:a="{A_NS}" val="accent1"/>')
        parsed = parse_color_element(scheme, theme, {"accent1": "accent1"})
        self.assertEqual(parsed["hex"], "990000")
        srgb = color_node(f'<a:srgbClr xmlns:a="{A_NS}" val="000066"/>')
        parsed = parse_color_element(srgb, theme, None)
        self.assertEqual(parsed["hex"], "000066")
        self.assertEqual(rgb_to_hex((153, 0, 0)), "990000")

    def test_committed_extract_is_traceable(self):
        sources = json.loads((DATA / "pptx_sources.json").read_text(encoding="utf-8"))
        pdf = json.loads((DATA / "pdf_sources.json").read_text(encoding="utf-8"))
        slides = json.loads((DATA / "pptx_slides.json").read_text(encoding="utf-8"))
        tokens = json.loads((DATA / "tokens.json").read_text(encoding="utf-8"))
        stats = json.loads((DATA / "pptx_statistics.json").read_text(encoding="utf-8"))
        self.assertEqual(sources["slide_count"], 65)
        self.assertEqual(pdf["page_count"], 65)
        self.assertEqual(len(slides), 65)
        self.assertEqual(slides[0]["slide"], 1)
        self.assertEqual(slides[-1]["slide"], 65)
        self.assertEqual(
            sources["pptx"]["sha256"],
            "5993f8be42a38fc9db407d191802b88cde8ee32e6207838fc2ccebf843f32dcc",
        )
        self.assertEqual(
            pdf["pdf"]["sha256"],
            "d6f5445730020fe6e6d02e9d52179bd91687a456b76be325e35f78160b5f5ba3",
        )
        self.assertEqual(tokens["observed_stable"]["canvas"]["header_bar"], "990000")
        self.assertEqual(tokens["observed_stable"]["accent"]["data_navy"], "000066")
        self.assertIn("000066", dict(stats["slide_text"]["colors_by_chars"]))
        self.assertTrue((DATA / "pptx_runs.jsonl").is_file())
        first = json.loads((DATA / "pptx_runs.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertIn("slide", first)
        self.assertIn("source_part", first)
        self.assertNotIn("text", first)

    def test_showcase_and_docs_exist(self):
        base = ROOT / "docs" / "design-language" / "extraction-01"
        for name in (
            "README.md",
            "EXTRACTION_REPORT.md",
            "DESIGN_LANGUAGE.md",
            "showcase/index.html",
        ):
            self.assertTrue((base / name).is_file(), name)
        html = (base / "showcase" / "index.html").read_text(encoding="utf-8")
        self.assertIn("#990000", html)
        self.assertIn("#000066", html)
        self.assertIn("Courier New", html)
        self.assertNotIn("site/style.css", html)


if __name__ == "__main__":
    unittest.main()
