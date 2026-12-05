# ratios: loc_comments=39:1 imports_exports=7:1 calls_definitions=25:3
"""Check the independent process contract and replay it when the pinned producers are supplied."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from skill_lib.qualification import _contract, qualify_scorer


ROOT = Path(__file__).resolve().parents[1]
SCORER = ROOT / "action-calibration/scripts/identify_rules.py"
PRODUCERS = os.environ.get("SKILL_LIB_QUALIFICATION_ROOTS")


class QualificationTests(unittest.TestCase):
    def test_contract_matches_native_stdout_stderr_and_exit(self):
        case, = _contract()["cases"]
        process = subprocess.run([sys.executable, str(SCORER), "-"],
                                 input=bytes.fromhex(case["environment"]["stdin_hex"]), capture_output=True)
        self.assertEqual((process.returncode, process.stdout.hex(), process.stderr.hex()),
                         (case["expected"]["exit_code"], case["expected"]["stdout_hex"], case["expected"]["stderr_hex"]))

    @unittest.skipUnless(PRODUCERS, "requires pinned Stack, UCHC, UCNS and EDCM Git objects")
    def test_packaged_scorer_and_negative_controls(self):
        paths = [Path(PRODUCERS) / name for name in ("stack", "uchc", "ucns", "edcm")]
        command = [sys.executable, "-m", "skill_lib.qualification"]
        for name, path in zip(("stack", "uchc", "ucns", "edcm"), paths):
            command.extend(("--" + name, str(path)))
        checked = subprocess.run(command, cwd=ROOT, capture_output=True)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        baseline = json.loads(checked.stdout)
        self.assertEqual(baseline["standing"], "PASS")
        self.assertEqual([row["id"] for row in baseline["cases"]], ["distinct-contexts-same-signature"])
        source = SCORER.read_text(encoding="utf-8")
        changed = source.replace('"discovery_signatures": len(signatures)', '"discovery_signatures": len(discovery)')
        defect = qualify_scorer(*paths, changed)
        self.assertEqual(defect["standing"], "FAIL")
        self.assertIn("stdout_hex", defect["cases"][0]["failures"])
        self.assertEqual(baseline["contract_sha256"], defect["contract_sha256"])
        self.assertNotEqual(baseline["program_receipt"], defect["program_receipt"])
        with self.assertRaises(ValueError):
            qualify_scorer(*paths, "import threading\n")


if __name__ == "__main__":
    unittest.main()
# ratios: loc_comments=39:1 imports_exports=7:1 calls_definitions=25:3
