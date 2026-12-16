from pathlib import Path
import subprocess
import unittest


class IntegerExplorerTests(unittest.TestCase):
    def test_browser_model_against_independent_node_oracle(self):
        project = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            ["node", "--test", "--test-reporter=tap", "tests/test_integer_model.mjs"],
            cwd=project, capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("# tests 8", result.stdout)
        self.assertIn("# pass 8", result.stdout)


if __name__ == "__main__":
    unittest.main()
