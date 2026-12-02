"""Smoke tests for the translator command-line scaffold."""

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "src" / "main.py"


class MainCliTests(unittest.TestCase):
    """Check the command-line interface of the scaffold."""

    def test_help_exits_successfully_and_describes_program(self) -> None:
        """Show usage and the program description with the help flag."""
        result = subprocess.run(
            [sys.executable, str(MAIN), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage:", result.stdout)
        self.assertIn("конфигурационного языка", result.stdout)

    def test_default_run_reports_scaffold_status(self) -> None:
        """Report the scaffold status when invoked without arguments."""
        result = subprocess.run(
            [sys.executable, str(MAIN)],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("пока не реализован", result.stdout)


if __name__ == "__main__":
    unittest.main()

