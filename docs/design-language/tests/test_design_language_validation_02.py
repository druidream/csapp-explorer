import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
VALIDATION = ROOT / "docs" / "design-language" / "validation-02"
VALIDATION_01 = ROOT / "docs" / "design-language" / "validation-01"
EXTRACTION = ROOT / "docs" / "design-language" / "extraction-01"
DATA = VALIDATION / "data"


class DesignLanguageValidation02Tests(unittest.TestCase):
    def test_prior_research_originals_remain(self):
        tokens = json.loads((EXTRACTION / "data" / "tokens.json").read_text(encoding="utf-8"))
        v1 = json.loads((VALIDATION_01 / "data" / "pdf_sources.json").read_text(encoding="utf-8"))
        v1_comparison = json.loads(
            (VALIDATION_01 / "data" / "comparison.json").read_text(encoding="utf-8")
        )
        self.assertEqual(tokens["observed_stable"]["accent"]["data_navy"], "000066")
        self.assertEqual(
            v1["pdf"]["sha256"],
            "8c666a4c5dc3239375d484b97ad1e52fd405d241044209a745fb7d3f3cdfa1d0",
        )
        self.assertEqual(v1_comparison["lecture_07_page_count"], 54)
        report = (VALIDATION_01 / "VALIDATION_REPORT.md").read_text(encoding="utf-8")
        self.assertIn("Gill Sans", report)

    def test_independent_extract_is_traceable(self):
        sources = json.loads((DATA / "pdf_sources.json").read_text(encoding="utf-8"))
        observations = json.loads(
            (DATA / "independent_observations.json").read_text(encoding="utf-8")
        )
        chrome = json.loads((DATA / "page_chrome.json").read_text(encoding="utf-8"))
        self.assertEqual(sources["page_count"], 39)
        self.assertEqual(
            sources["pdf"]["sha256"],
            "e2a4b91655e4c057958119efc1d4a30c70aec2791f9f7554a618987a19a289b4",
        )
        self.assertTrue(observations["comparison_deferred"])
        self.assertEqual(observations["method"], "independent_pdf_extract_then_geometry")
        self.assertEqual(chrome["no_header_pages"], [])
        self.assertEqual(len(chrome["header_pages"]), 39)
        self.assertEqual(chrome["wordmark_font_page_counts"]["TimesNewRomanPS-BoldMT"], 39)
        self.assertTrue(observations["measured_absences"]["text_color_009999"])
        self.assertTrue(observations["measured_absences"]["text_color_262699"])

    def test_comparison_and_hypotheses(self):
        comparison = json.loads((DATA / "comparison.json").read_text(encoding="utf-8"))
        hypotheses = json.loads((DATA / "hypotheses.json").read_text(encoding="utf-8"))
        families = json.loads((DATA / "color_family_distances.json").read_text(encoding="utf-8"))
        findings = json.loads(
            (DATA / "three_lecture_findings.json").read_text(encoding="utf-8")
        )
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
        self.assertEqual(by_id["data-navy-000066"]["verdict"], "Confirmed")
        self.assertEqual(by_id["data-navy-coursewide"]["verdict"], "Contradicted")
        self.assertEqual(by_id["wordmark-times-bold"]["verdict"], "Confirmed")
        self.assertEqual(by_id["hyperlink-009999"]["verdict"], "Unverified")
        self.assertIn("000066", comparison["lecture_17_and_02_only"])
        self.assertEqual(
            {item["id"] for item in hypotheses["hypotheses"]},
            {
                "visual-identity",
                "shared-visual-vocabulary",
                "contextual-encoding",
                "color-families",
                "universality-versus-rule",
            },
        )
        navy = next(
            pair
            for pair in families["pairs"]
            if pair["a"] == "000066" and pair["b"] == "262699"
        )
        self.assertFalse(navy["nearby"])
        self.assertTrue(findings["consolidation_not_performed"])

    def test_reports_exist_and_site_untouched_by_validation_docs(self):
        report = (VALIDATION / "VALIDATION_REPORT.md").read_text(encoding="utf-8")
        summary = (VALIDATION / "THREE_LECTURE_FINDINGS.md").read_text(encoding="utf-8")
        self.assertIn("Confirmed", report)
        self.assertIn("Maintainer Review", report)
        self.assertIn("pre-Consolidation", summary)
        self.assertNotIn("site/style.css", report)
        self.assertTrue((VALIDATION / "README.md").is_file())
        self.assertTrue((VALIDATION / "scripts" / "run_validation.py").is_file())


if __name__ == "__main__":
    unittest.main()
