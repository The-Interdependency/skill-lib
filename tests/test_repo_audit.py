# ratios: loc_comments=203:1 imports_exports=13:1 calls_definitions=128:12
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
    from uchc_construction.ordered_tree import close_tree, recover_tree
except ImportError:
    public_checkout = None


@unittest.skipUnless(public_checkout or os.environ.get("SKILL_LIB_REQUIRE_MCP") == "1", "install the auditor dependencies")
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

    def test_uchc_native_bindings_select_actual_write_in_four_languages(self):
        samples = {
            "add.c": "unsigned int add(void) {\n unsigned int x = 4U;\n x = 9U;\n return x;\n}\n",
            "add.cpp": "int main() {\n int x = 4;\n x = 9;\n return x;\n}\n",
            "Add.java": "class Add { static int add() {\n int x = 4;\n x = 9;\n return x;\n} }\n",
            "add.rs": "fn add() -> u32 {\n let mut x: u32 = 4;\n x = 9;\n x\n}\n",
        }
        for file, data in samples.items():
            (self.root / file).write_text(data)
        receipt, model = self.run_audit()
        for file in samples:
            with self.subTest(file=file):
                info = model["uchc"]["files"][file]
                self.assertIn("binding_receipt", info, model["function_graphs"]["coverage"])
                reads = [e for e in model["function_graphs"]["consumes"]
                         if e["file"] == file and e["kind"] == "reaching_write"]
                read, = reads
                self.assertEqual(read["line"], 4)
                self.assertNotEqual(read["declaration_token"], read["write_token"])
                writes = [e for e in model["function_graphs"]["emits"]
                          if e["file"] == file and e["kind"] == "binding_write"]
                self.assertEqual([e["line"] for e in writes if e["to"] == read["from"]], [3])
                self.assertIn(info["binding_profile"],
                              graph_file(self.reports, receipt["id"], "human.html").read_text())

        (self.root / "add.c").write_text(samples["add.c"].replace(" x = 9U;", ""))
        _, changed = self.run_audit()
        read, = [e for e in changed["function_graphs"]["consumes"] if e["file"] == "add.c"]
        self.assertEqual(read["declaration_token"], read["write_token"])

    def test_call_replay_is_load_bearing_and_reproducible_from_public_graph(self):
        (self.root / "use.py").write_bytes(b"# coding: latin-1\r\ndef caf\xe9(): return 1\r\n"
                                          b"def run(): return caf\xe9() + caf\xe9()\r\n")
        _, model = self.run_audit()
        index = model["uchc"]["call_index"]
        first, second = model["dependencies"]["intrafile"]
        self.assertNotEqual(first["uchc_root"], second["uchc_root"])
        self.assertEqual(first["callee"], "use.py::caf\xe9")
        row = (index["symbols"].index(first["caller"]), index["symbols"].index(first["callee"]),
               first["line"], first["site"])
        packet = close_tree(row, index["profile"])
        self.assertEqual(packet["closed_receipt"], first["uchc_root"])
        self.assertEqual(recover_tree(packet, index["profile"]), row)

        self.reports = self.reports.parent / "refused"
        (self.root / "use.py").write_bytes((self.root / "use.py").read_bytes() + b"# changed\r\n")
        def reverse_first_call(row, profile):
            return close_tree((row[1], row[0], *row[2:]) if row[3] == 0 else row, profile)
        with patch("uchc_construction.ordered_tree.close_tree", side_effect=reverse_first_call):
            receipt, damaged = self.run_audit()
        remaining, = damaged["dependencies"]["intrafile"]
        self.assertEqual(remaining["site"], 1)
        failure, = damaged["failures"]
        self.assertEqual((failure["stage"], failure["file"], failure["site"]), ("call_replay", "use.py", 0))
        self.assertEqual(receipt["uchc_status"], "partial")
        self.assertIn("call_replay", graph_file(self.reports, receipt["id"], "human.html").read_text())

    def test_source_replay_failure_preserves_other_file_and_msdmd(self):
        from pubskill_lib.audit_uchc import _replayed_text
        (self.root / "bad.py").write_text("def damaged(): return 1\n")
        (self.root / "good.py").write_text("def leaf(): return 2\ndef run(): return leaf()\n")
        def damaged(runtime, data, encoding, language):
            if b"damaged" in data:
                raise ValueError("damaged source occurrence")
            return _replayed_text(runtime, data, encoding, language)
        with patch("pubskill_lib.audit_uchc._replayed_text", side_effect=damaged):
            receipt, report = self.run_audit()
        self.assertEqual(report["uchc"]["files"]["bad.py"]["status"], "source_failed")
        self.assertEqual(report["dependencies"]["intrafile"][0]["callee"], "good.py::leaf")
        self.assertIn("bad.py::damaged", report["msdmd"]["unmatched_functions"])
        self.assertIn("damaged source occurrence", graph_file(self.reports, receipt["id"], "human.html").read_text())

    def test_unavailable_runtime_emits_pair_with_independent_declarations(self):
        (self.root / "one.py").write_text("def x(): return 1\ndef y(): return x()\n")
        with patch("pubskill_lib.audit_uchc.probe_runtime", side_effect=ImportError("missing producer")):
            receipt, report = self.run_audit()
        self.assertEqual((receipt["status"], receipt["uchc_status"], receipt["msdmd_status"]),
                         ("partial", "failed", "complete"))
        self.assertEqual(report["function_graphs"]["functions"], [])
        self.assertIn("one.py::y", report["msdmd"]["unmatched_functions"])
        self.assertEqual(report["uchc"]["files"]["one.py"]["status"], "runtime_unavailable")
        self.assertIn("missing producer", graph_file(self.reports, receipt["id"], "human.html").read_text())

    def test_msdmd_failure_preserves_uchc_graph(self):
        (self.root / "one.py").write_text("def x(): return 1\ndef y(): return x()\n")
        with patch("msdmd.collect.collect", side_effect=RuntimeError("reader unavailable")):
            receipt, report = self.run_audit()
        self.assertEqual((receipt["uchc_status"], receipt["msdmd_status"]), ("complete", "failed"))
        self.assertEqual(report["dependencies"]["intrafile"][0]["callee"], "one.py::x")
        self.assertIn("reader unavailable", graph_file(self.reports, receipt["id"], "human.html").read_text())

    def test_unavailable_native_reader_is_not_reported_complete(self):
        (self.root / "app.ts").write_text("export function f(){return 1}\n")
        with patch("msdmd.native_code.run_node", side_effect=FileNotFoundError("node")):
            receipt, report = self.run_audit()
        self.assertTrue(any(r["status"] == "runtime-unavailable" for r in report["msdmd"]["reader_runs"]), report["msdmd"])
        self.assertNotEqual(receipt["msdmd_status"], "complete")
        self.assertEqual(report["msdmd"]["status"], receipt["msdmd_status"])
        failure, = [f for f in report["failures"] if f["stage"] == "msdmd"]
        self.assertIn("typescript-compiler", failure["reason"])
        self.assertNotEqual(receipt["status"], "complete")
        self.assertGreater(receipt["failure_count"], 0)

    def test_address_only_msdmd_diagnostic_renders_with_its_address(self):
        for name in ("a", "b"):
            (self.root / f"{name}.py").write_text(f"# === DOCS ===\n# id: shared\n# === END DOCS ===\n{name} = 1\n")
        (self.root / "c.py").write_text("# === DEPENDENCIES ===\n# id: user\n#   requires: shared\n"
                                        "# === END DEPENDENCIES ===\nz = 1\n")
        receipt, report = self.run_audit()
        diagnostic, = [d for d in report["msdmd"]["diagnostics"] if d["code"] == "ambiguous_edge_target"]
        self.assertNotIn("file", diagnostic["source"])
        self.assertIn("c.py#block/DEPENDENCIES/user", graph_file(self.reports, receipt["id"], "human.html").read_text())

    def test_clone_failure_publishes_both_views_with_unknown_revision(self):
        with patch("pubskill_lib.checkout.public_checkout", side_effect=OSError("unavailable")):
            receipt = write_audit(self.url, self.reports)
        self.assertIsNone(receipt["checkout"]["commit"])
        self.assertEqual(receipt["status"], "failed")
        for name in ("human.html", "model.json"):
            self.assertIn("checkout", graph_file(self.reports, receipt["id"], name).read_text())

    def test_invalid_url_does_not_publish_graphs(self):
        with self.assertRaises(ValueError):
            write_audit("file:///tmp/repository", self.reports)
        self.assertFalse(self.reports.exists())
# ratios: loc_comments=203:1 imports_exports=13:1 calls_definitions=128:12
