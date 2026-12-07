# ratios: loc_comments=108:1 imports_exports=9:1 calls_definitions=72:5
"""Check the independent process contract and replay it when the pinned producers are supplied."""
import json
from copy import deepcopy
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import unittest

from skill_lib.qualification import _contract, _validate_receipt, qualify_python_contract, qualify_scorer


ROOT = Path(__file__).resolve().parents[1]
SCORER = ROOT / "action-calibration/scripts/identify_rules.py"
PRODUCERS = os.environ.get("SKILL_LIB_QUALIFICATION_ROOTS")


class QualificationTests(unittest.TestCase):
    def test_contract_matches_native_stdout_stderr_and_exit(self):
        for case in _contract()["cases"]:
            with self.subTest(case=case["id"]):
                process = subprocess.run([sys.executable, str(SCORER), "-"],
                                         input=bytes.fromhex(case["environment"]["stdin_hex"]), capture_output=True)
                self.assertEqual((process.returncode, process.stdout.hex(), process.stderr.hex()),
                                 (case["expected"]["exit_code"], case["expected"]["stdout_hex"], case["expected"]["stderr_hex"]))

    def test_receipt_must_bind_exact_cases_and_aggregate(self):
        contract = _contract()
        program_digest = sha256(SCORER.read_bytes()).hexdigest()
        contract_digest = sha256(json.dumps(contract, ensure_ascii=True).encode("ascii")).hexdigest()
        baseline = {"schema": "the-interdependency.python-program-observation", "version": "1.0.0",
                    "execution": "interpreted-program-with-declared-native-library-adapters",
                    "standing": "PASS", "program_sha256": program_digest, "contract_sha256": contract_digest,
                    "program_receipt": "a" * 64, "obligation_source": contract["obligation_source"],
                    "cases": [{"id": c["id"], "requirement": c["requirement"], "expected": c["expected"],
                               "standing": "PASS", "failures": [], "observation_jaccard": 1,
                               "observed": {"exit_code": c["expected"]["exit_code"],
                                            "stdout": {"type": "bytes", "hex": c["expected"]["stdout_hex"]},
                                            "stderr": {"type": "bytes", "hex": c["expected"]["stderr_hex"]},
                                            "termination": {"kind": "exit", "code": c["expected"]["exit_code"]},
                                            "effects": [], "provenance": {}}}
                              for c in contract["cases"]]}

        def validate(receipt, code=0):
            return _validate_receipt(receipt, code, contract, program_digest, contract_digest)

        self.assertEqual(validate(baseline)["standing"], "PASS")
        for case_rows in (baseline["cases"][:-1], baseline["cases"] + baseline["cases"][-1:],
                          list(reversed(baseline["cases"]))):
            with self.subTest(case_rows=case_rows):
                with self.assertRaisesRegex(ValueError, "exact declared case sequence"):
                    validate({**baseline, "cases": case_rows})
        for key in ("program_sha256", "contract_sha256", "program_receipt", "obligation_source"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "does not identify"):
                validate({**baseline, key: "wrong"})
        changed = deepcopy(baseline)
        changed["cases"][0]["expected"]["exit_code"] = False
        with self.assertRaisesRegex(ValueError, "does not identify the supplied obligation"):
            validate(changed)
        changed = deepcopy(baseline)
        del changed["cases"][0]["observed"]["stdout"]
        with self.assertRaisesRegex(ValueError, "observation and standing"):
            validate(changed)
        changed = deepcopy(baseline)
        changed["cases"][0].update(standing="FAIL", failures=["stdout_hex"])
        with self.assertRaisesRegex(ValueError, "aggregate standing"):
            validate(changed)
        self.assertEqual(validate({**changed, "standing": "FAIL"}, 1)["cases"][0]["standing"], "FAIL")
        changed["cases"][1].update(standing="UNRESOLVED", reason="outside profile")
        self.assertEqual(validate({**changed, "standing": "FAIL"}, 1)["cases"][1]["standing"], "UNRESOLVED")
        with self.assertRaisesRegex(ValueError, "inconsistent checker exit"):
            validate({**baseline, "standing": "FAIL"})
        with self.assertRaisesRegex(ValueError, "outside profile"):
            validate({"standing": "UNRESOLVED", "reason": "outside profile"}, 2)

    def test_invalid_contract_rejected_before_replay(self):
        contract = _contract()
        with self.assertRaisesRegex(ValueError, "nonempty cases"):
            qualify_python_contract((ROOT,) * 4, "", {**contract, "cases": []})
        with self.assertRaisesRegex(ValueError, "unique"):
            qualify_python_contract((ROOT,) * 4, "", {**contract, "cases": contract["cases"] * 2})
        with self.assertRaisesRegex(ValueError, "portable Python file basename"):
            qualify_python_contract((ROOT,) * 4, "", contract, source_name="../other.py")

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
        self.assertEqual([row["id"] for row in baseline["cases"]],
                         ["distinct-contexts-same-signature", "distinct-signatures", "ambiguous-discovery"])
        self.assertTrue(all(row["standing"] == "PASS" for row in baseline["cases"]))
        source = SCORER.read_text(encoding="utf-8")
        changed = source.replace('"discovery_signatures": len(signatures)', '"discovery_signatures": len(discovery)')
        defect = qualify_scorer(*paths, changed)
        self.assertEqual(defect["standing"], "FAIL")
        self.assertIn("stdout_hex", defect["cases"][0]["failures"])
        self.assertEqual([row["standing"] for row in defect["cases"]], ["FAIL", "PASS", "PASS"])
        self.assertEqual(baseline["contract_sha256"], defect["contract_sha256"])
        self.assertNotEqual(baseline["program_receipt"], defect["program_receipt"])
        decision_defect = qualify_scorer(*paths, source.replace("elif len(candidates) > 1:", "elif len(candidates) > 2:"))
        self.assertEqual([row["standing"] for row in decision_defect["cases"]], ["PASS", "PASS", "FAIL"])
        self.assertIn("exit_code", decision_defect["cases"][2]["failures"])

        selected = _contract()
        selected["cases"] = selected["cases"][1:2]
        reuse = qualify_python_contract(paths, source, selected, source_name="identify_rules.py")
        self.assertEqual(reuse["standing"], "PASS")
        self.assertEqual([row["id"] for row in reuse["cases"]], ["distinct-signatures"])
        self.assertNotEqual(baseline["contract_sha256"], reuse["contract_sha256"])
        with self.assertRaises(ValueError):
            qualify_scorer(*paths, "import threading\n")


if __name__ == "__main__":
    unittest.main()
# ratios: loc_comments=108:1 imports_exports=9:1 calls_definitions=72:5
