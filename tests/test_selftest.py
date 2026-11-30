"""Runs the script's built-in self-test: every collector against canned web responses, and every
offline step (cleaning, audit, analysis, validation, comparison, purge and the PDF) on synthetic data.
It makes no network calls. Set SELFTEST_DIR to keep its output, otherwise a temporary folder is used."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "titus-scraper" / "scripts" / "titus_scraper.py"


class SelfTest(unittest.TestCase):
    def test_selftest_passes(self):
        out = os.environ.get("SELFTEST_DIR") or tempfile.mkdtemp(prefix="titus_scraper_selftest_")
        run = subprocess.run([sys.executable, str(SCRIPT), "selftest", "--data", out],
                             capture_output=True, text=True, timeout=1800)
        tail = (run.stdout + run.stderr)[-4000:]
        self.assertEqual(run.returncode, 0, tail)
        self.assertIn("selftest passed", run.stdout + run.stderr, tail)


if __name__ == "__main__":
    unittest.main()
