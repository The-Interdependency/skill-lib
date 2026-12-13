"""Run with python -m unittest tests.test_licensing_skill from the repo root."""

import hashlib
from pathlib import Path
import unittest

from msdmd.readers import read_native
from skill_lib.mcp_catalog import CatalogError, SkillCatalog

ROOT = Path(__file__).resolve().parents[1]


class LicensingTests(unittest.TestCase):
    def test_metadata_is_required_in_one_direction(self):
        catalog = SkillCatalog(ROOT)
        plan = catalog.activate(["licensing"])["skills"]
        self.assertEqual([row["name"] for row in plan], ["msdmd", "licensing"])
        for kind in ("depends_on", "load_with"):
            self.assertIn({"kind": kind, "source": "licensing"}, plan[0]["reasons"])
        reverse = catalog.activate(["msdmd"])["skills"]
        self.assertNotIn("licensing", [row["name"] for row in reverse])
        with self.assertRaisesRegex(CatalogError, "required skill is unavailable"):
            SkillCatalog(ROOT, allowed=["licensing"]).activate(["licensing"])

    def test_document_evidence_never_claims_legal_interpretation(self):
        cases = [
            (b"SPDX-License-Identifier: MIT OR MPL-2.0", "MIT OR MPL-2.0", "declared"),
            (b"Mozilla Public License Version 2.0", "MPL-2.0", "derived"),
            (b"MIT License", "hmmm", "derived"),
        ]
        for data, expression, standing in cases:
            with self.subTest(expression=expression):
                digest = hashlib.sha256(data).hexdigest()
                _, facts, _, diagnostics = read_native(Path("LICENSE"), data, {
                    "repo": "example/demo", "revision": "a" * 40,
                    "file": "LICENSE", "content_sha256": digest,
                })
                fact, = [f for f in facts if f["kind"] == "license-declaration"]
                self.assertEqual(fact["source"]["content_sha256"], digest)
                self.assertEqual(fact["subject"]["scope"], "document")
                self.assertEqual(fact["standing"], standing)
                value = fact["native"]["value"]
                self.assertEqual(value["expression"], expression)
                self.assertEqual(value["legal_interpretation"], "not-performed")
                expected = ["unrecognized_license_text"] if expression == "hmmm" else []
                self.assertEqual([d["code"] for d in diagnostics], expected)
