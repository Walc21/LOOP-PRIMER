"""Re-certify the frozen AMKL corpus with the real Lean verifier.

Run with AMKL_TEST_LEAN_TOOLCHAIN pointing to the Lean 4.28.0 toolchain.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import amkl_corpus  # noqa: E402


@unittest.skipUnless(os.environ.get("AMKL_TEST_LEAN_TOOLCHAIN"), "Lean toolchain is not configured")
class AMKLCorpusLeanIntegration(unittest.TestCase):
    def test_reference_routes_reproduce_the_committed_certification(self):
        document = amkl_corpus.validate(Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"]))
        committed = json.loads((amkl_corpus.CORPUS / amkl_corpus.VALIDATION).read_text())
        self.assertEqual(document, committed)
        for problem in document["problems"].values():
            for route in problem["routes"].values():
                self.assertEqual(route["status"], "certified")


if __name__ == "__main__":
    unittest.main()
