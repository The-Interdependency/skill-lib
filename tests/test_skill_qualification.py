"""Verify native Markdown mapping, refusal, and cross-lane qualification standing."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from msdmd.collect import collect
from skill_lib.mcp_assets import SkillAssets
from skill_lib.mcp_catalog import SkillCatalog
from skill_lib.qualification import _contract
from skill_lib.skill_qualification import (MARKDOWN, PROFILE, SKILL, bind_markdown,
                                           qualify_skill, _python_lane, _contract_digest)

ROOT = Path(__file__).resolve().parents[1]


class SkillQualificationTests(unittest.TestCase):
    def setUp(self):
        self.assets = SkillAssets(ROOT, SkillCatalog(ROOT))
        self.declaration = self.assets.read_file(SKILL, MARKDOWN)
        self.contract = _contract()

    def change(self, text):
        return {**self.declaration, "text": text, "sha256": sha256(text.encode()).hexdigest()}

    def test_native_frontmatter_and_declared_case_linkage(self):
        result = bind_markdown(self.declaration, self.contract, PROFILE)
        self.assertEqual([r["case"] for r in result["requirements"]], [c["id"] for c in self.contract["cases"]])
        for r in result["requirements"]:
            self.assertIn(r["excerpt"], self.declaration["text"].splitlines()[r["source_line"] - 1])
        self.assertEqual(result["execution"], "not-applicable")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skill.md").write_text(self.declaration["text"], encoding="utf-8")
            report = collect(root, "org/fixture", snapshot_identity=True)
        native = next(row for row in report["facts"] if row["kind"] == "frontmatter")
        manifest = json.loads(self.declaration["text"].split("---\n", 2)[1])
        self.assertEqual(native["native"]["value"]["fields"], manifest)

    def test_missing_changed_or_ambiguous_declaration_never_passes(self):
        source = self.declaration["text"]
        with self.assertRaisesRegex(ValueError, "digest"):
            bind_markdown({**self.declaration, "sha256": "0" * 64}, self.contract, PROFILE)
        excerpt = self.contract["cases"][2]["requirement"]
        body = source.rsplit(excerpt, 1)
        for changed in (body[0] + "Changed statement." + body[1], source + "\n" + excerpt,
                        source.replace('"case": "ambiguous-discovery"', '"case": "unregistered"'),
                        source.replace('"profile": "rule-scorer/1"', '"profile": "other"'),
                        source.replace('"excerpt": "' + self.contract["cases"][0]["requirement"] + '"',
                                       '"excerpt": "' + excerpt + '"'),
                        source.replace('"excerpt": "' + excerpt + '"',
                                       '"excerpt": "Several survivors leave the choice unresolved."')):
            with self.subTest(changed=changed[:100]), self.assertRaises(ValueError):
                bind_markdown(self.change(changed), self.contract, PROFILE)

    def lane(self, standing):
        return {"standing": standing, "program_sha256": self.assets.read_file(SKILL, "scripts/identify_rules.py")["sha256"],
                "contract_sha256": _contract_digest(self.contract)}

    def test_profile_must_be_registered_and_missing_lanes_cannot_pass(self):
        with self.assertRaisesRegex(ValueError, "unregistered"):
            qualify_skill("invented", (), (), assets=self.assets)
        with patch("skill_lib.skill_qualification._python_lane", return_value=self.lane("PASS")), \
                patch("skill_lib.rust_qualification.qualify_rust", side_effect=ValueError("compiler unavailable")):
            result = qualify_skill(PROFILE, (), (), assets=self.assets)
        self.assertEqual(result["standing"], "UNRESOLVED")
        self.assertIn("compiler unavailable", result["lanes"]["native-translation"]["hmmm"])
        self.assertEqual(result["markdown"]["standing"], "PASS")

    def test_failures_are_not_erased_by_another_passing_lane(self):
        for first, second, expected in (("PASS", "PASS", "PASS"), ("FAIL", "PASS", "FAIL"),
                                        ("UNRESOLVED", "FAIL", "FAIL")):
            with patch("skill_lib.skill_qualification._python_lane", return_value=self.lane(first)), \
                    patch("skill_lib.rust_qualification.qualify_rust", return_value=self.lane(second)):
                result = qualify_skill(PROFILE, (), (), assets=self.assets)
            self.assertEqual(result["standing"], expected)

    def test_lane_identity_mismatch_cannot_pass(self):
        with patch("skill_lib.skill_qualification._python_lane", return_value=self.lane("PASS")), \
                patch("skill_lib.rust_qualification.qualify_rust", return_value={"standing": "PASS"}):
            result = qualify_skill(PROFILE, (), (), assets=self.assets)
        self.assertEqual(result["standing"], "UNRESOLVED")

    def test_control_requires_targeted_detection_and_unaffected_cases(self):
        source = self.assets.read_file(SKILL, "scripts/identify_rules.py")["text"]
        ids = [c["id"] for c in self.contract["cases"]]
        for standings, expected in ((["FAIL", "PASS", "PASS"], "PASS"),
                                     (["PASS", "PASS", "PASS"], "FAIL"),
                                     (["FAIL", "FAIL", "PASS"], "FAIL")):
            defect = {"standing": "FAIL" if "FAIL" in standings else "PASS",
                      "cases": [{"id": i, "standing": s} for i, s in zip(ids, standings, strict=True)]}
            with patch("skill_lib.skill_qualification.qualify_python_contract",
                       side_effect=[{"standing": "PASS"}, defect]):
                result = _python_lane((), source, self.contract)
            self.assertEqual(result["standing"], expected)
