import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATION = ROOT / "docs" / "design-language" / "validation-01"
EXTRACTION = ROOT / "docs" / "design-language" / "extraction-01"
DATA = VALIDATION / "data"


class DesignLanguageValidationTests(unittest.TestCase):
    def test_extraction_01_originals_remain(self):
        tokens = json.loads((EXTRACTION / "data" / "tokens.json").read_text(encoding="utf-8"))
        pdf = json.loads((EXTRACTION / "data" / "pdf_sources.json").read_text(encoding="utf-8"))
        self.assertEqual(tokens["observed_stable"]["canvas"]["header_bar"], "990000")
        self.assertEqual(tokens["observed_stable"]["accent"]["data_navy"], "000066")
        self.assertEqual(
            pdf["pdf"]["sha256"],
            "d6f5445730020fe6e6d02e9d52179bd91687a456b76be325e35f78160b5f5ba3",
        )
        language = (EXTRACTION / "DESIGN_LANGUAGE.md").read_text(encoding="utf-8")
        self.assertIn("Times New Roman Bold 12 pt", language)
        self.assertIn("`#000066`", language)

    def test_independent_extract_is_traceable(self):
        sources = json.loads((DATA / "pdf_sources.json").read_text(encoding="utf-8"))
        observations = json.loads(
            (DATA / "independent_observations.json").read_text(encoding="utf-8")
        )
        chrome = json.loads((DATA / "page_chrome.json").read_text(encoding="utf-8"))
        self.assertEqual(sources["page_count"], 54)
        self.assertEqual(
            sources["pdf"]["sha256"],
            "8c666a4c5dc3239375d484b97ad1e52fd405d241044209a745fb7d3f3cdfa1d0",
        )
        self.assertTrue(observations["comparison_deferred"])
        self.assertEqual(observations["method"], "independent_pdf_extract_then_geometry")
        self.assertEqual(chrome["no_header_pages"], [2, 8, 10, 11, 12, 13, 16])
        self.assertEqual(len(chrome["header_pages"]), 47)
        self.assertTrue(observations["measured_absences"]["text_color_000066"])
        self.assertTrue(observations["measured_absences"]["text_color_009999"])

    def test_comparison_classifies_findings(self):
        comparison = json.loads((DATA / "comparison.json").read_text(encoding="utf-8"))
        self.assertEqual(comparison["method"], "compare_after_independent_extract")
        verdicts = {item["verdict"] for item in comparison["findings"]}
        self.assertEqual(
            verdicts,
            {
                "Confirmed",
                "Extended",
                "Contradicted",
                "Context-specific",
                "Unverified",
            },
        )
        by_id = {item["id"]: item for item in comparison["findings"]}
        self.assertEqual(by_id["header-universal"]["verdict"], "Contradicted")
        self.assertEqual(by_id["data-navy-000066"]["verdict"], "Contradicted")
        self.assertEqual(by_id["title-calibri-bold-36"]["verdict"], "Confirmed")
        self.assertEqual(by_id["hyperlink-009999"]["verdict"], "Unverified")
        self.assertEqual(by_id["yellow-green-code-panels"]["verdict"], "Context-specific")
        self.assertIn("000066", comparison["lecture_02_only_text_colors"])
        self.assertIn("262699", comparison["lecture_07_only_text_colors"])

    def test_report_exists_and_site_untouched_by_validation_docs(self):
        report = (VALIDATION / "VALIDATION_REPORT.md").read_text(encoding="utf-8")
        self.assertIn("Confirmed", report)
        self.assertIn("Contradicted", report)
        self.assertIn("Maintainer Review", report)
        self.assertNotIn("site/style.css", report)
        self.assertTrue((VALIDATION / "README.md").is_file())
        self.assertTrue((VALIDATION / "scripts" / "run_validation.py").is_file())


if __name__ == "__main__":
    unittest.main()
