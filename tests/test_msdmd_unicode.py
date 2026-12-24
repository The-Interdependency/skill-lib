# ratios: loc_comments=42:2 imports_exports=8:1 calls_definitions=24:2
"""Regression for the Stack scorer-filters.json witness in skill-lib PR #175."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TSC = ROOT / "msdmd/node_modules/typescript/bin/tsc"


class UnicodeCollectionTest(unittest.TestCase):
    def test_json_and_typescript_preserve_source_strings(self):
        # A code unit and the six characters spelling its escape are distinct.
        expected = {"\ud800": ["\ud800", "\udfff", r"\ud800", "�", "é", "e\u0301", "𐀀"]}
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "output"
            out.mkdir()
            source = Path(temp) / "source"
            source.mkdir()
            data = json.dumps(expected).encode("ascii")
            (source / "witness.json").write_bytes(data)
            shutil.copyfile(ROOT / "msdmd/collection.ts", Path(temp) / "collection.ts")
            command = [sys.executable, "-m", "msdmd.collect", "--root", str(source),
                       "--repo", "example/fixture", "--snapshot-identity", "--strict"]

            for count in (1, 65):
                with self.subTest(facts=count):
                    for index in range(count - 1):
                        (source / f"{index}.json").write_text("{}", encoding="ascii")
                    for flags in (["--json", "--out", str(out / "result.json")],
                                  ["--import-path", "../collection", "--out", str(out / "result.ts")]):
                        args = [*command, *flags]
                        subprocess.run(args, cwd=ROOT, check=True)
                        subprocess.run([*args, "--check"], cwd=ROOT, check=True)
                    result = json.loads((out / "result.json").read_text(encoding="utf-8"))
                    self.assertEqual(len(result["facts"]), count)
                    fact = next(f for f in result["facts"] if f["source"]["file"] == "witness.json")
                    self.assertEqual(fact["native"]["value"], expected)
                    self.assertEqual(fact["source"]["content_sha256"], hashlib.sha256(data).hexdigest())
                    subprocess.run(["node", str(TSC), "--strict", "--skipLibCheck", "--target",
                                    "ES2022", "--module", "commonjs", "result.ts"], cwd=out, check=True)
                    subprocess.run(["node", "-e", "require('node:assert/strict').deepStrictEqual("
                                    "require('./result.js').default, require('./result.json'))"],
                                   cwd=out, check=True)
# ratios: loc_comments=42:2 imports_exports=8:1 calls_definitions=24:2
