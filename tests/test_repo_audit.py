# ratios: loc_comments=111:1 imports_exports=11:1 calls_definitions=67:6
"""A declared call can survive in metadata after its source call is removed."""

from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from skill_lib.repo_audit import graph_file, read_page, write_audit

try:
    from pubskill_lib.checkout import public_checkout
except ImportError:
    public_checkout = None


@unittest.skipUnless(public_checkout, "install the repo-audit extra")
class RepositoryAuditTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name, "fixture")
        self.reports = Path(tmp.name, "reports")
        self.root.mkdir()
        self.url = "https://github.com/fixture/example"
        subprocess.run(["git", "init", "-q", self.root], check=True)

    def run_audit(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.root), *args], text=True).strip()

        git("add", ".")
        git("-c", "user.name=Fixture", "-c", "user.email=test@example.org", "commit", "-qm", "snapshot")
        revision = git("rev-parse", "HEAD")

        @contextmanager
        def local_clone(url):
            self.assertEqual(self.url, url)
            with TemporaryDirectory() as tmp:
                clone = Path(tmp, "clone")
                subprocess.run(["git", "clone", "-q", "--depth=1", self.root.as_uri(), clone], check=True)
                yield clone, revision

        with patch("pubskill_lib.checkout.public_checkout", local_clone):
            receipt = write_audit(self.url, self.reports)
        self.assertEqual(receipt["checkout"]["commit"], revision)
        model = graph_file(self.reports, receipt["id"], "model.json").read_bytes()
        self.assertEqual(sha256(model).hexdigest(), receipt["graphs"]["model.json"]["sha256"])
        return receipt, json.loads(model)

    def test_compare_and_render_after_source_and_metadata_mutations(self):
        (self.root / "dep.py").write_text("def inc(x): return x + 1\n")
        (self.root / "foreign.rs").write_text("fn f() {}\n")
        main = self.root / "main.py"
        main.write_text("# === DEPENDENCIES ===\n# id: fixture\n#   calls: dep.py::inc\n"
                        "#   imports: dep\n# === END DEPENDENCIES ===\n"
                        "from dep import inc as plus\n"
                        "def local(x): return x\n"
                        "def run(x): return plus(local(x))\n"
                        "def dynamic(f): return f()\n"
                        "raise RuntimeError('target executed')\n")
        receipt, baseline = self.run_audit()
        intra, = baseline["dependencies"]["intrafile"]
        inter, = baseline["dependencies"]["interfile"]
        self.assertEqual((intra["caller"], intra["callee"]), ("main.py::run", "main.py::local"))
        self.assertEqual((inter["caller"], inter["callee"], inter["line"]),
                         ("main.py::run", "dep.py::inc", 8))
        self.assertTrue(inter["declarations"])
        self.assertFalse(intra["declarations"])
        self.assertTrue(any(e["kind"] == "argument" and e["scope"] == "interfile"
                            and e["endpoint_file"] == "dep.py" for e in baseline["function_graphs"]["emits"]))
        self.assertTrue(any(e["kind"] == "call_result" and e["scope"] == "intrafile"
                            for e in baseline["function_graphs"]["consumes"]))
        checks = baseline["msdmd"]
        self.assertEqual(checks["native_dependencies"][0]["status"], "observed_file_pair")
        self.assertEqual([r["status"] for r in checks["dependency_declarations"]],
                         ["corroborated", "native_declaration"])
        gaps = baseline["function_graphs"]["coverage"]["unresolved"]
        self.assertTrue(any(g["file"] == "foreign.rs" for g in gaps))
        self.assertTrue(any(g["file"] == "main.py" and g["line"] == 9 for g in gaps))
        human = graph_file(self.reports, receipt["id"], "human.html").read_bytes()
        self.assertIn(b'<svg', human)
        self.assertIn(b'dep.py::inc', human)
        cursor = 0
        chunks = []
        while cursor is not None:
            page = read_page(self.reports, receipt["id"], "human.html", cursor, 53)
            chunks.append(page["text"])
            cursor = page["next_offset"]
        self.assertEqual("".join(chunks).encode(), human)

        main.write_text(main.read_text().replace("calls: dep.py::inc", "calls: main.py::local"))
        _, changed = self.run_audit()
        self.assertEqual(baseline["function_graphs"], changed["function_graphs"])
        self.assertFalse(changed["dependencies"]["interfile"][0]["declarations"])
        self.assertTrue(changed["dependencies"]["intrafile"][0]["declarations"])

        main.write_text(main.read_text().replace("plus(local(x))", "plus(x)"))
        _, stale = self.run_audit()
        self.assertFalse(stale["dependencies"]["intrafile"])
        self.assertEqual(stale["msdmd"]["dependency_declarations"][0]["status"], "declaration_only")
        self.assertEqual(len(stale["dependencies"]["interfile"]), 1)
        with self.assertRaises(ValueError):
            graph_file(self.reports, receipt["id"], "../model.json")

    @unittest.skipUnless(os.environ.get("PUBSKILL_TYPESCRIPT"), "configure the pinned TypeScript reader")
    def test_typescript_calls_and_imports_agree_across_files(self):
        (self.root / "lib.ts").write_text("export function twice(x:number){return x+x}")
        (self.root / "main.ts").write_text("import {twice as f} from './lib';\n"
                                           "function local(x:number){return f(x)}\n"
                                           "export function start(){return local(2)}")
        (self.root / "example_msdmd.ts").write_text("function fake() { return 0; }")
        _, model = self.run_audit()
        self.assertEqual(model["dependencies"]["interfile"][0]["callee"], "lib.ts::twice")
        self.assertEqual(model["dependencies"]["intrafile"][0]["caller"], "main.ts::start")
        self.assertEqual(model["msdmd"]["native_dependencies"][0]["status"], "observed_file_pair")
        self.assertEqual(model["function_graphs"]["coverage"]["excluded_generated_outputs"], ["example_msdmd.ts"])

    def test_invalid_url_does_not_publish_graphs(self):
        with self.assertRaises(ValueError):
            write_audit("file:///tmp/repository", self.reports)
        self.assertFalse(self.reports.exists())
# ratios: loc_comments=111:1 imports_exports=11:1 calls_definitions=67:6
