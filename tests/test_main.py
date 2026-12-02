"""Test the translator through its command-line interface."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "src" / "main.py"
USAGE_ERROR = 2
TRANSLATION_ERROR = 1


def run_cli(*args, source=b"", cwd=ROOT):
    """Run the CLI with UTF-8 output and optional input bytes."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(MAIN), *args],
        cwd=cwd,
        input=source,
        capture_output=True,
        check=False,
    )


class MainCliTests(unittest.TestCase):
    """Check help, file output, and failures."""

    def test_help(self):
        """Show the output flag in the help message."""
        result = run_cli("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"--output", result.stdout)

    def test_output_is_required(self):
        """Report a usage error when the output flag is missing."""
        result = run_cli()
        self.assertEqual(result.returncode, USAGE_ERROR)
        self.assertIn(b"--output", result.stderr)

    def test_examples(self):
        """Convert each example and check its computed values."""
        cases = {
            "web": ("health_port", ["8081"]),
            "library": ("label", ["Раздел: История"]),
            "greenhouse": ("range", ["22", "26"]),
        }
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.xml"
            for name, (entry, expected) in cases.items():
                with self.subTest(example=name):
                    source = (ROOT / "examples" / f"{name}.cfg").read_bytes()
                    result = run_cli(
                        "-o", output.name, source=source, cwd=directory
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, b"")
                    root = ET.parse(output).getroot()
                    constant = root.find(f"constant[@name='{entry}']")
                    values = list(constant.itertext())
                    self.assertEqual(
                        [value for value in values if value.strip()], expected
                    )

    def test_invalid_input_preserves_output(self):
        """Report errors on stderr and preserve an existing output file."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.xml"
            output.write_bytes(b"previous")
            for source in (b"bad: 0xG", b"bad: @{unknown}", b"\xff"):
                with self.subTest(source=source):
                    result = run_cli("--output", str(output), source=source)
                    self.assertEqual(result.returncode, TRANSLATION_ERROR)
                    self.assertIn("Ошибка".encode(), result.stderr)
                    self.assertEqual(output.read_bytes(), b"previous")

    def test_output_write_error(self):
        """Report an error when the output path is a directory."""
        with tempfile.TemporaryDirectory() as directory:
            result = run_cli("-o", directory, source=b"x: 0x1")
        self.assertEqual(result.returncode, TRANSLATION_ERROR)
        self.assertIn("Ошибка".encode(), result.stderr)
