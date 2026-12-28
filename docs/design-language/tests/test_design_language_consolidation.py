import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FOUNDATION = ROOT / "docs" / "design-language" / "consolidation-01"
EXTRACTION = ROOT / "docs" / "design-language" / "extraction-01"
VALIDATION_01 = ROOT / "docs" / "design-language" / "validation-01"
VALIDATION_02 = ROOT / "docs" / "design-language" / "validation-02"


class DesignLanguageConsolidationTests(unittest.TestCase):
    def test_prior_research_originals_remain(self):
        tokens = json.loads((EXTRACTION / "data" / "tokens.json").read_text(encoding="utf-8"))
        v1 = json.loads((VALIDATION_01 / "data" / "pdf_sources.json").read_text(encoding="utf-8"))
        v2 = json.loads((VALIDATION_02 / "data" / "pdf_sources.json").read_text(encoding="utf-8"))
        self.assertEqual(tokens["observed_stable"]["accent"]["data_navy"], "000066")
        self.assertEqual(
            v1["pdf"]["sha256"],
            "8c666a4c5dc3239375d484b97ad1e52fd405d241044209a745fb7d3f3cdfa1d0",
        )
        self.assertEqual(
            v2["pdf"]["sha256"],
            "e2a4b91655e4c057958119efc1d4a30c70aec2791f9f7554a618987a19a289b4",
        )
        language = (EXTRACTION / "DESIGN_LANGUAGE.md").read_text(encoding="utf-8")
        self.assertIn("Times New Roman Bold 12 pt", language)
        findings = (VALIDATION_02 / "THREE_LECTURE_FINDINGS.md").read_text(encoding="utf-8")
        self.assertIn("pre-Consolidation", findings)

    def test_foundation_is_self_contained_and_traceable(self):
        language = (FOUNDATION / "DESIGN_LANGUAGE.md").read_text(encoding="utf-8")
        colors = json.loads((FOUNDATION / "data" / "colors.json").read_text(encoding="utf-8"))
        type_data = json.loads(
            (FOUNDATION / "data" / "typography.json").read_text(encoding="utf-8")
        )
        evidence = json.loads(
            (FOUNDATION / "data" / "evidence_index.json").read_text(encoding="utf-8")
        )
        for phrase in (
            "Observed",
            "Induced",
            "Suggested",
            "Visual Identity",
            "Shared Visual Vocabulary",
            "Contextual Encoding",
            "Typography",
            "#000066",
            "#262699",
            "#ADADEB",
            "not a rule",
        ):
            self.assertIn(phrase, language)
        self.assertEqual(colors["identity"]["header"]["hex"], "990000")
        navy = {item["hex"] for item in colors["text_colors"]}
        self.assertIn("000066", navy)
        self.assertIn("262699", navy)
        families = {item["id"]: item for item in colors["families"]}
        pale_lav = {item["hex"] for item in families["pale-lavender"]["members"]}
        sat_lav = {item["hex"] for item in families["saturated-lavender"]["members"]}
        self.assertIn("D1D1F0", pale_lav)
        self.assertIn("ADADEB", sat_lav)
        self.assertNotIn("ADADEB", pale_lav)
        unmerged = {(item["a"], item["b"]) for item in colors["unmerged_pairs"]}
        self.assertIn(("000066", "262699"), unmerged)
        self.assertEqual(type_data["hierarchy"][0]["size_pt"], 36)
        self.assertEqual(
            evidence["sources"]["validation_02"]["pdf_sha256"],
            "e2a4b91655e4c057958119efc1d4a30c70aec2791f9f7554a618987a19a289b4",
        )
        self.assertTrue(any(claim["id"] == "navy-pair-unmerged" for claim in evidence["claims"]))

    def test_showcase_presents_variants_without_site_styles(self):
        html = (FOUNDATION / "showcase" / "index.html").read_text(encoding="utf-8")
        for token in (
            "#990000",
            "#000066",
            "#262699",
            "#ADADEB",
            "#D1D1F0",
            "#F6F5BD",
            "#FFFF99",
            "Gill Sans",
            "Arial Narrow",
            "Observed",
            "Induced",
            "Suggested",
        ):
            self.assertIn(token, html)
        self.assertNotIn("site/style.css", html)
        self.assertTrue((FOUNDATION / "README.md").is_file())
        self.assertTrue((FOUNDATION / "DESIGN_LANGUAGE.md").is_file())


if __name__ == "__main__":
    unittest.main()
