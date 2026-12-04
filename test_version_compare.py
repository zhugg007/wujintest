"""Standard-library regression tests for version_compare."""

import subprocess
import sys
import unittest
from pathlib import Path

from version_compare import compare_versions


class VersionComparisonTests(unittest.TestCase):
    def test_comparison_cases(self):
        cases = [
            ("1.2.10", "1.2.3", 1),
            ("1.9", "1.10", -1),
            ("2", "1.999", 1),
            ("1.2", "1.2.0.0", 0),
            ("1.2", "1.2.0.1", -1),
            ("01.002.000", "1.2", 0),
            ("0", "0.0", 0),
            ("0.0.1", "0", 1),
            ("9" * 5000, "1" + "0" * 5000, -1),
        ]
        for left, right, expected in cases:
            with self.subTest(left=left[:40], right=right[:40]):
                self.assertEqual(compare_versions(left, right), expected)
                self.assertEqual(compare_versions(right, left), -expected)

    def test_invalid_versions(self):
        for invalid in ("", " 1", "1 ", "1\n", ".1", "1.", "1..2", "-1", "+1", "v1", "1.a", "1.0-rc1", "1+build", "１", None, 1):
            with self.subTest(version=invalid):
                with self.assertRaises(ValueError):
                    compare_versions(invalid, "1")
                with self.assertRaises(ValueError):
                    compare_versions("1", invalid)

    def run_cli(self, *args):
        script = Path(__file__).with_name("version_compare.py")
        return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)

    def test_cli_success(self):
        result = self.run_cli("1.2.10", "1.2.3")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "1.2.10 > 1.2.3")

    def test_cli_invalid_input(self):
        result = self.run_cli("bad", "1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("error:", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_cli_missing_argument(self):
        self.assertEqual(self.run_cli("1").returncode, 2)


if __name__ == "__main__":
    unittest.main()
