"""Test candidate provenance, field requirements, and CLI classification on collected sources."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from msdmd.collect import collect
from msdmd.obligation_plan import main
from skill_lib.obligation_plan import obligation_plan
from tools.propagate_skills import main as propagate


OWNER = """# === CONTRACTS ===
# id: stable
#   given: the same item arrives twice
#   then: return one item
# === END CONTRACTS ===
# === CAPABILITIES ===
# id: items
#   outputs: unique item list
# === END CAPABILITIES ===
# === BOUNDARIES ===
# id: effects
#   network_boundary: none
# === END BOUNDARIES ===
import json
raise RuntimeError("source was executed during planning")
"""
WITNESS = """# === CHECKS ===
# id: two_items
#   proves: stable
#   call: self::repeat
#   mutates: none
#   cleanup: none
# === END CHECKS ===
def repeat(): pass
"""


class ObligationPlanTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.owner = self.root / "owner.py"
        self.owner.write_text(OWNER)
        (self.root / "witness.py").write_text(WITNESS)

    def collect(self, **kw):
        return collect(self.root, "org/fixture", snapshot_identity=True, **kw)

    def test_candidates_are_source_qualified_and_keep_witnesses_as_claims(self):
        report = obligation_plan(self.collect())
        candidate, = report["candidates"]
        self.assertEqual((candidate["given"], candidate["then"]),
                         ("the same item arrives twice", "return one item"))
        self.assertEqual(candidate["source"]["file"], "owner.py")
        self.assertRegex(candidate["source"]["content_sha256"], "^[0-9a-f]{64}$")
        witness, = candidate["declared_witnesses"]
        self.assertIn("/witness.py#block/CHECKS/two_items", witness)
        self.assertEqual(report["execution"], "not-run")

    def test_ambiguous_witness_target_never_attaches_to_either_owner(self):
        (self.root / "another.py").write_text(OWNER)
        report = obligation_plan(self.collect())
        self.assertEqual(len(report["candidates"]), 2)
        self.assertEqual([c["declared_witnesses"] for c in report["candidates"]], [[], []])

    def test_missing_output_unknown_boundary_and_absent_dependency_fail_independently(self):
        requirements = [
            "owner.py::CAPABILITIES::items::outputs",
            "owner.py::BOUNDARIES::effects::network_boundary",
        ]
        convention = self.collect()["facts"]
        dependency = next(f for f in convention if f["kind"] == "dependency")
        native = [{"file": "owner.py", "convention": dependency["convention"]["namespace"], "kind": "dependency"}]
        baseline = obligation_plan(self.collect(required_facts=native), requirements)
        self.assertEqual([r["status"] for r in baseline["required_fields"]], ["declared"] * 2)
        self.assertEqual(baseline["native_requirements"][0]["status"], "provided")
        self.owner.write_text(OWNER.replace("#   outputs: unique item list\n", "")
                              .replace("network_boundary: none", "network_boundary: hmmm")
                              .replace("import json", ""))
        changed = obligation_plan(self.collect(required_facts=native), requirements)
        self.assertEqual([r["status"] for r in changed["required_fields"]],
                         ["unresolved", "missing-in-selected-declaration"])
        self.assertEqual(changed["native_requirements"][0]["sources"][0]["status"],
                         "not-found-in-extracted-subset")

    def test_incomplete_inspection_is_unresolved(self):
        self.owner.write_text(OWNER + "\ndef ")
        report = obligation_plan(self.collect(), ["owner.py::CAPABILITIES::items::outputs"])
        self.assertEqual(report["required_fields"][0]["status"], "unresolved")
        self.assertFalse(report["candidates"])

    def test_expected_hmmm_is_a_testable_result(self):
        self.owner.write_text(OWNER.replace("then: return one item", "then: report hmmm for the missing item"))
        report = obligation_plan(self.collect(required_sources=["absent.py"]))
        self.assertEqual(report["candidates"][0]["then"], "report hmmm for the missing item")
        self.assertEqual(report["required_source_gaps"][0]["source"]["file"], "absent.py")

    def test_deleting_only_c_declaration_and_block_free_json(self):
        c_file = self.root / "unit.c"
        function = "int value(int x) { return x; }\n"
        c_file.write_text("// === CAPABILITIES ===\n// id: value\n//   outputs: integer\n"
                          "// === END CAPABILITIES ===\n" + function)
        (self.root / "settings.json").write_text('{"value": 1}\n')
        requirements = ["unit.c::CAPABILITIES::value::outputs", "settings.json::CAPABILITIES::value::outputs"]
        original = self.collect()
        state = next(s for s in original["discovery"] if s["file"] == "unit.c")
        if state["status"] != "supported":
            self.skipTest("C native reader unavailable")
        self.assertEqual([r["status"] for r in obligation_plan(original, requirements)["required_fields"]],
                         ["unresolved", "declared"])
        c_file.write_text(function)
        self.assertEqual([r["status"] for r in obligation_plan(self.collect(), requirements)["required_fields"]],
                         ["unresolved", "missing-in-selected-declaration"])

    def test_unknown_obligation_blocks_candidate_and_cli(self):
        self.owner.write_text(OWNER.replace("then: return one item", "then: hmmm"))
        collection = self.collect()
        path = self.root / "receipt.json"
        path.write_text(json.dumps(collection))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main([str(path)])
        self.assertEqual(code, 1)
        report = json.loads(output.getvalue())
        self.assertFalse(report["candidates"])
        self.assertEqual(len(report["unresolved_contracts"]), 1)

    def test_retired_invalid_and_conflicting_witnesses_cannot_supply_claims(self):
        path = self.root / "witness.py"
        for contents in (WITNESS.replace("#   call:", "#   deprecated: v1\n#   call:"),
                         WITNESS + "\ndef ", WITNESS + WITNESS):
            with self.subTest(contents=contents):
                path.write_text(contents)
                report = obligation_plan(self.collect())
                self.assertEqual(report["candidates"][0]["declared_witnesses"], [])

    def test_changed_source_identity_and_retired_field_cannot_meet_requirements(self):
        self.owner.write_text(OWNER.replace("#   outputs:", "#   deprecated: v1\n#   outputs:"))
        collection = self.collect()
        contract = next(d for d in collection["declarations"] if d["block"] == "CONTRACTS")
        contract["source"]["content_sha256"] = "0" * 64
        report = obligation_plan(collection, ["owner.py::CAPABILITIES::items::outputs"])
        self.assertFalse(report["candidates"])
        self.assertTrue(report["unresolved_contracts"])
        self.assertEqual(report["required_fields"][0]["status"], "unresolved")

    def test_propagated_cli_runs_in_an_isolated_consumer(self):
        receipt = self.root / "receipt.json"
        receipt.write_text(json.dumps(self.collect()))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(propagate([str(self.root), "--skills", "test-build", "--apply"]), 0)
        # Isolated Python excludes the checkout, PYTHONPATH and all installed wheels.
        result = subprocess.run(
            [sys.executable, "-IS", "-c",
             "import runpy,sys; sys.path.insert(0,'.agents/skills');"
             "sys.argv=['obligation_plan','receipt.json'];"
             "runpy.run_module('msdmd.obligation_plan',run_name='__main__')"],
            cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["candidates"][0]["then"], "return one item")

    def test_invalid_external_inputs_have_actionable_errors(self):
        with self.assertRaisesRegex(ValueError, "schema-2 JSON object"):
            obligation_plan(None)
        c = self.collect()
        with self.assertRaisesRegex(ValueError, "list of FILE"):
            obligation_plan(c, "owner.py")
        with self.assertRaisesRegex(ValueError, "expected FILE"):
            obligation_plan(c, ["bad"])
        del c["declarations"][0]["fields"]
        with self.assertRaisesRegex(ValueError, "record.*fields"):
            obligation_plan(c, ["owner.py::BOUNDARIES::effects::network_boundary"])

    def test_absent_scope_and_empty_plan_do_not_pass(self):
        collection = self.collect(block_names=("CAPABILITIES",))
        with self.assertRaisesRegex(ValueError, "did not inspect CONTRACTS"):
            obligation_plan(collection)
        self.owner.write_text("pass\n")
        path = self.root / "receipt.json"
        path.write_text(json.dumps(self.collect()))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main([str(path)]), 3)
