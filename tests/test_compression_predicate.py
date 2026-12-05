"""Qualify the conjunction in a real audit instruction, including its mutation.

Run the native and UCHC witnesses with Python 3.12+, UCHC a11, its pinned
Rust/UCNS extra, and rustc: python tests/test_compression_predicate.py.
Normal suite discovery also runs the standalone compressor regressions.
"""
from importlib.util import find_spec
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.char_compress_check import compress_text

ORIGINAL = ("If repository identity or governing authority cannot be resolved, "
            "stop that boundary as `hmmm`.")
MUTATION = ORIGINAL.replace("identity or governing", "identity and governing")
# Inputs say which prerequisite is unresolved. Outcomes say whether work stops.
CASES = ((False, False), (False, True), (True, False), (True, True))
EXPECTED = {"or": [False, True, True, True], "and": [False, False, False, True]}
RUST = """fn main() {
    for identity in [false, true] {
        for authority in [false, true] {
            println!("{}", identity || authority);
        }
    }
}
"""
NATIVE = all(find_spec(pkg) for pkg in ("uchc_operators", "rust_gonol", "ucns")) and shutil.which("rustc")


class CompressionPredicateTests(unittest.TestCase):
    def test_source_instruction_and_mutation_keep_their_join(self):
        source = (ROOT / "repo-audit-repair/SKILL.md").read_text(encoding="utf-8")
        self.assertIn(ORIGINAL, " ".join(source.split()))
        for wording, connective in ((ORIGINAL, "or"), (MUTATION, "and")):
            with self.subTest(connective=connective):
                skeleton = compress_text(wording)
                self.assertEqual(skeleton.get("connective_occurrences"), [[3, connective]])
                self.assertIn(connective, skeleton["frozen_bones"])
                self.assertIn("cannot", skeleton["frozen_bones"])
                self.assertEqual(skeleton["hmmm"], ["hmmm"])

    def test_repeated_connectives_keep_position_case_and_word_boundaries(self):
        self.assertEqual(compress_text("X AND (Y or Z) AND coordinator")["connective_occurrences"],
                         [[1, "AND"], [4, "or"], [7, "AND"]])
        self.assertNotEqual(compress_text("X and Y or Z and W"), compress_text("X and Y or Z or W"))

    def test_unicode_words_and_paths_keep_embedded_connectives_out_of_the_predicate(self):
        payload = "andé βor and\u0301 β\u0301or .and foo/or ./and: x.and https://x.test/?a=or A and: B OR."
        skeleton = compress_text(payload)
        self.assertEqual([word for _, word in skeleton["connective_occurrences"]], ["and", "OR"])
        self.assertIn("and\u0301", skeleton["flesh"])
        self.assertIn("https://x.test/?a=or", skeleton["flesh"])

    @unittest.skipUnless(NATIVE, "requires UCHC with its Rust extra and rustc")
    def test_native_and_compressed_truth_tables(self):
        from rust_gonol import construct, replay
        from uchc_operators import replay as replay_operator, resolve

        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            for wording, connective in ((ORIGINAL, "or"), (MUTATION, "and")):
                original = (RUST if wording == ORIGINAL else RUST.replace("||", "&&")).encode()
                physical = construct(original, source_id="predicate.rs")
                source, executable = root / "predicate.rs", root / "predicate"
                source.write_bytes(replay(physical, original=original))
                subprocess.run(["rustc", "--edition=2021", source, "-o", executable], check=True)
                observed = subprocess.check_output([executable], text=True).splitlines()
                self.assertEqual(observed, [str(stop).lower() for stop in EXPECTED[connective]])
                join = compress_text(wording)["connective_occurrences"][0][1]
                readings = [resolve(f"identity {join} authority", profile="boolean",
                                    bindings={"identity": left, "authority": right}) for left, right in CASES]
                self.assertEqual([replay_operator(row)["value"] for row in readings], EXPECTED[connective])


if __name__ == "__main__":
    if not NATIVE:
        raise SystemExit("Install UCHC a11 with its Rust/UCNS extra and rustc to run the full qualification.")
    unittest.main()
