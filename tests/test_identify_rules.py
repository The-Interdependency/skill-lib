# ratios: loc_comments=126:1 imports_exports=8:1 calls_definitions=64:13
"""Behavioral checks for the finite rule scorer and its normal CLI."""
from copy import deepcopy
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import unittest


SKILL = Path(__file__).resolve().parents[1] / "action-calibration"
SCRIPT = SKILL / "scripts/identify_rules.py"
EXAMPLE = SKILL / "examples/rule-identification.json"
identify = runpy.run_path(str(SCRIPT))["identify"]


class RuleIdentificationTest(unittest.TestCase):
    def setUp(self):
        self.study = json.loads(EXAMPLE.read_bytes())

    def cli(self, raw):
        return subprocess.run([sys.executable, str(SCRIPT), "-"], input=raw, text=True,
                              capture_output=True, check=False)

    def test_fixture_predictions_and_external_observations(self):
        for case in self.study["cases"]:
            outcomes = {}
            for key, mode in (("strict-utf8", "strict"), ("replace-invalid", "replace")):
                try:
                    bytes.fromhex(case["id"]).decode("utf-8", errors=mode)
                    outcomes[key] = "decoded"
                except UnicodeDecodeError:
                    outcomes[key] = "refused"
            self.assertEqual(case["predictions"], outcomes)
            self.assertEqual(case["observed"], outcomes["strict-utf8"])
        run = subprocess.run([sys.executable, str(SCRIPT), str(EXAMPLE)], text=True, capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual((result["status"], result["discovery_survivors"]), ("IDENTIFIED", ["strict-utf8"]))

    def test_unicode_study_on_ascii_streams(self):
        text = EXAMPLE.read_text(encoding="utf-8").replace("strict-utf8", "α")
        for escaped in (False, True):
            with self.subTest(escaped=escaped):
                body = json.dumps(json.loads(text), ensure_ascii=escaped).encode("utf-8")
                run = subprocess.run([sys.executable, str(SCRIPT), "-"], input=body, capture_output=True,
                                     env={**os.environ, "PYTHONIOENCODING": "ascii:strict"})
                self.assertEqual(run.returncode, 0, run.stderr)
                result = json.loads(run.stdout.decode("utf-8"))
                self.assertEqual((result["status"], result["discovery_survivors"]), ("IDENTIFIED", ["α"]))

    def test_single_declared_rule_can_be_falsified_but_never_distinguished(self):
        self.study["hypotheses"] = ["strict-utf8"]
        for case in self.study["cases"]:
            del case["predictions"]["replace-invalid"]
        run = self.cli(json.dumps(self.study))
        self.assertEqual(run.returncode, 3)
        self.assertEqual(json.loads(run.stdout)["status"], "UNRESOLVED")
        for index in (0, -1):
            with self.subTest(index=index):
                altered = deepcopy(self.study)
                row = altered["cases"][index]
                row["observed"] = "refused" if row["observed"] == "decoded" else "decoded"
                self.assertEqual(identify(altered)["status"], "FALSIFIED")

    def test_discovery_trace_shows_first_occurrence_order_and_actual_eliminations(self):
        ordinary, separating, validation = self.study["cases"]
        self.study["cases"] = [validation, ordinary, separating, ordinary]
        self.assertEqual(identify(self.study)["discovery_trace"], [
            {"case": "41", "remaining": 2, "eliminated": []},
            {"case": "80", "remaining": 1, "eliminated": ["replace-invalid"]}])
        self.study["cases"] = [separating, ordinary, validation]
        self.assertEqual(identify(self.study)["discovery_trace"], [
            {"case": "80", "remaining": 1, "eliminated": ["replace-invalid"]},
            {"case": "41", "remaining": 1, "eliminated": []}])

    def test_100_repeats_cannot_replace_the_distinguishing_case(self):
        initial, _, held = self.study["cases"]
        self.study["cases"] = [initial] * 100 + [held]
        result = identify(self.study)
        self.assertTrue(result["repeat_invariant"])
        self.assertEqual((result["discovery_observations"], result["discovery_contexts"],
                          result["discovery_signatures"]), (100, 1, 1))
        self.assertEqual(result["discovery_survivors"], self.study["hypotheses"])
        self.assertEqual(result["validation_survivors"], ["strict-utf8"])
        self.assertEqual(result["status"], "UNRESOLVED")
        self.assertEqual(self.cli(json.dumps(self.study)).returncode, 3)

    def test_distinct_contexts_can_share_a_discovery_signature(self):
        ordinary, separating, held = self.study["cases"]
        second_ascii = {**ordinary, "id": "42"}
        self.study["cases"] = [ordinary, second_ascii, separating, held]
        result = identify(self.study)
        self.assertEqual(result["discovery_contexts"], 3)
        self.assertEqual(result["discovery_signatures"], 2)

    def test_failed_heldout_has_an_observable_counterexample(self):
        self.study["cases"][-1]["observed"] = "decoded"
        run = self.cli(json.dumps(self.study))
        self.assertEqual(run.returncode, 1)
        result = json.loads(run.stdout)
        self.assertEqual(result["status"], "FALSIFIED")
        self.assertEqual(result["discovery_survivors"], ["strict-utf8"])
        self.assertEqual(result["validation_survivors"], [])
        self.assertEqual(result["validation_failures"], [
            {"case": "e282", "hypothesis": "strict-utf8", "predicted": "refused", "observed": "decoded"}])

    def test_no_discovery_survivor_and_missing_holdout_are_distinct(self):
        self.study["cases"].pop()
        result = identify(self.study)
        self.assertEqual((result["status"], result["discovery_survivors"]), ("UNRESOLVED", ["strict-utf8"]))
        self.study["cases"][0]["observed"] = "refused"
        result = identify(self.study)
        self.assertEqual((result["status"], result["discovery_survivors"]), ("FALSIFIED", []))

    def test_missing_unregistered_and_malformed_values_are_invalid(self):
        for value in (None, {}, [], "refuse", False):
            with self.subTest(value=value):
                study = deepcopy(self.study)
                study["cases"][1]["observed"] = value
                self.assertRaises(ValueError, identify, study)
        del self.study["cases"][1]["observed"]
        self.assertEqual(self.cli(json.dumps(self.study)).returncode, 2)
        self.study["cases"][1]["observed"] = "refused"
        del self.study["cases"][2]["predictions"]["replace-invalid"]
        self.assertRaises(ValueError, identify, self.study)

    def test_leaked_context_conflicting_repeat_and_duplicate_json_key(self):
        duplicate = deepcopy(self.study["cases"][0])
        self.study["cases"].append(duplicate)
        duplicate["split"] = "validation"
        with self.assertRaisesRegex(ValueError, "both discovery and validation"):
            identify(self.study)
        duplicate.update(split="discovery", observed="refused")
        with self.assertRaisesRegex(ValueError, "conflicting repeat"):
            identify(self.study)
        run = self.cli('{"hypotheses":["x"],"hypotheses":["y"]}')
        self.assertEqual(run.returncode, 2)
        self.assertIn("duplicate JSON field", run.stderr)


if __name__ == "__main__":
    unittest.main()
# ratios: loc_comments=126:1 imports_exports=8:1 calls_definitions=64:13
