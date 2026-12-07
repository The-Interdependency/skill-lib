# ratios: loc_comments=118:1 imports_exports=11:1 calls_definitions=84:7
"""Check a frozen native qualifier and replay it when exact producers are available."""
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from skill_lib.qualification import _contract
from skill_lib.rust_qualification import (DECISIVE_CASE, LANES, PINS, PROCESS_FIELDS, SOURCE_SHA256,
                                          _case_row, _contract_bytes, _snapshot, _validate_report, qualify_rust)


ROOT = Path(__file__).resolve().parents[1]
SCORER = ROOT / "action-calibration/scripts/identify_rules.py"
PRODUCERS = os.environ.get("SKILL_LIB_RUST_QUALIFICATION_ROOTS")


class RustQualificationTests(unittest.TestCase):
    def test_contract_refuses_unadmitted_process_inputs_and_missing_control(self):
        contract = _contract()
        self.assertEqual(_contract_bytes(contract), json.dumps(contract, ensure_ascii=True).encode("ascii"))
        changed = deepcopy(contract)
        changed["cases"][0]["environment"]["argv"] = ["other.py", "other-input"]
        with self.assertRaisesRegex(ValueError, "stdin-only"):
            _contract_bytes(changed)
        changed = deepcopy(contract)
        changed["cases"] = [case for case in changed["cases"] if case["id"] != DECISIVE_CASE]
        with self.assertRaisesRegex(ValueError, DECISIVE_CASE):
            _contract_bytes(changed)

    def test_unpinned_source_is_never_launched(self):
        with patch("skill_lib.rust_qualification._tools") as tools:
            result = qualify_rust(None, None, None, source="print('not the declared program')\n")
        self.assertEqual(result["standing"], "UNRESOLVED")
        self.assertIn("pinned", result["reason"])
        tools.assert_not_called()

    def test_missing_compiler_is_unresolved(self):
        with patch("skill_lib.rust_qualification.shutil.which", return_value=None):
            result = qualify_rust(None, None, None, source=SCORER.read_bytes())
        self.assertEqual(result["standing"], "UNRESOLVED")
        self.assertIn("cargo 1.85.0 unavailable", result["reason"])
        self.assertEqual(result["program_sha256"], SOURCE_SHA256)

    def test_exact_process_bytes_are_load_bearing_and_domain_refusal_is_unresolved(self):
        case = _contract()["cases"][0]
        expected = {field: case["expected"][field] for field in PROCESS_FIELDS}
        actual = {lane: dict(expected) for lane in LANES}
        self.assertEqual(_case_row(case, actual)["standing"], "PASS")
        actual["native_rust"]["stdout_hex"] = expected["stdout_hex"][:-2]
        row = _case_row(case, actual)
        self.assertEqual(row["standing"], "FAIL")
        self.assertEqual(row["differences"]["native_rust"], ["stdout_hex"])
        actual["native_rust"] = {"exit_code": 2, "stdout_hex": "",
                                 "stderr_hex": b"Invalid study: outside scalar JSON profile: refusal\n".hex()}
        self.assertEqual(_case_row(case, actual)["standing"], "UNRESOLVED")
        actual["reverse_python"]["exit_code"] = 42
        row = _case_row(case, actual)
        self.assertEqual(row["standing"], "FAIL")
        self.assertEqual(row["refused_lanes"], ["native_rust"])
        self.assertEqual(row["differences"]["reverse_python"], ["exit_code"])

    def test_wrong_commit_dirty_tree_and_nested_root_are_refused(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            repo = root / "repo"
            repo.mkdir()
            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE)
            git("init", "-q")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            forge = repo / "research/rust-gonol"
            forge.mkdir(parents=True)
            (forge / "example.txt").write_text("pinned", encoding="ascii")
            git("add", ".")
            git("commit", "-qm", "fixture")
            with self.assertRaisesRegex(ValueError, "revision"):
                _snapshot("stack", repo, root / "wrong")
            revision = git("rev-parse", "HEAD").decode().strip()
            with patch.dict(PINS, stack=revision):
                with self.assertRaisesRegex(ValueError, "repository root"):
                    _snapshot("stack", forge, root / "nested")
                (forge / "example.txt").write_text("changed", encoding="ascii")
                with self.assertRaisesRegex(ValueError, "clean checkout"):
                    _snapshot("stack", repo, root / "dirty")
                git("restore", ".")
                _snapshot("stack", repo, root / "archived")
                self.assertEqual((root / "archived/research/rust-gonol/example.txt").read_text(), "pinned")

    @unittest.skipUnless(PRODUCERS, "requires exact Stack, UCHC and UCNS checkouts and Rust/Cargo 1.85.0")
    def test_pinned_native_processes_and_seeded_decision_defect(self):
        paths = [Path(PRODUCERS) / name for name in ("stack", "uchc", "ucns")]
        contract = _contract()
        result = qualify_rust(*paths, contract=contract, source=SCORER.read_bytes())
        self.assertEqual(result["standing"], "PASS", result.get("reason", result.get("standing")))
        self.assertEqual(result["program_sha256"], SOURCE_SHA256)
        self.assertEqual(result["contract_sha256"], sha256(_contract_bytes(contract)).hexdigest())
        self.assertEqual([row["id"] for row in result["cases"]], [case["id"] for case in contract["cases"]])
        for row in result["cases"]:
            self.assertEqual(row["standing"], "PASS")
            self.assertEqual(row["observed"], {lane: row["expected"] for lane in LANES})
        self.assertEqual(result["mutation"]["standing"], "PASS")
        self.assertEqual(result["mutation"]["detected"], [DECISIVE_CASE])
        self.assertEqual(result["mutation"]["unaffected"], [case["id"] for case in contract["cases"] if case["id"] != DECISIVE_CASE])
        self.assertTrue(result["mutation"]["all_lanes_agree"])
        self.assertEqual(len(result["domain_refusals"]), 6)
        self.assertTrue(all(row["refused"] for row in result["domain_refusals"].values()))
        self.assertEqual(len(result["fixed_source_refusals"]), 2)
        self.assertTrue(all(row["refused"] for row in result["fixed_source_refusals"].values()))
        identity = {key: result[key] for key in ("program_sha256", "contract_sha256", "producer_revisions", "source_owner_revision")}
        lost_case = deepcopy(result)
        lost_case["cases"].pop()
        with self.assertRaisesRegex(ValueError, "process cases"):
            _validate_report(lost_case, identity, contract)
        missing_control = deepcopy(result)
        missing_control["domain_refusals"] = {}
        with self.assertRaisesRegex(ValueError, "refusal controls"):
            _validate_report(missing_control, identity, contract)
        concealed = deepcopy(result)
        concealed["mutation"]["detected"] = []
        with self.assertRaisesRegex(ValueError, "sensitivity"):
            _validate_report(concealed, identity, contract)


if __name__ == "__main__":
    unittest.main()
# ratios: loc_comments=118:1 imports_exports=11:1 calls_definitions=84:7
