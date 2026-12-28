"""Product release has no dependency on research extraction artifacts."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class ResearchBoundaryTests(unittest.TestCase):
    def test_generated_evidence_stays_outside_product_checkout(self):
        for stage in ("extraction-01", "validation-01", "validation-02"):
            data = ROOT / "docs" / "design-language" / stage / "data"
            files = [p for p in data.rglob("*") if p.is_file()]
            self.assertFalse(files, f"{stage}: restore only in a separate research checkout.")
