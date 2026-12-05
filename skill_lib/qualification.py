# ratios: loc_comments=87:4 imports_exports=12:2 calls_definitions=30:3
"""Check the packaged rule scorer against a separately authored process obligation."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from .mcp_assets import SkillAssets
from .mcp_catalog import SkillCatalog
from .mcp_data import catalog_root


STACK = "bd4d1d09b1e8fa0e8d21b620bbc2e98017d5ea88"
INSTRUMENT = "research/edcm/python_contracts"
ASSET = "scripts/identify_rules.py"


def _contract():
    """Two distinct discovery contexts have one signature. A third case is held out."""
    predictions = {"A": "yes", "B": "no"}
    study = {"hypotheses": ["A", "B"], "outcomes": ["yes", "no"], "cases": [
        {"id": name, "split": split, "predictions": predictions, "observed": "yes"}
        for name, split in (("first", "discovery"), ("second", "discovery"), ("held", "validation"))
    ]}
    expected = {
        "status": "IDENTIFIED", "reason": "One discovery candidate matched all held-out observations.",
        "discovery_trace": [{"case": "first", "remaining": 1, "eliminated": ["B"]},
                            {"case": "second", "remaining": 1, "eliminated": []}],
        "discovery_survivors": ["A"], "validation_survivors": ["A"], "validation_failures": [],
        "discovery_observations": 2, "discovery_contexts": 2, "discovery_signatures": 1,
        "validation_contexts": 1, "repeat_invariant": True,
    }
    stdout = (json.dumps(expected, indent=2) + "\n").encode("ascii")
    return {"schema": "the-interdependency.python-program-contract", "version": "1.0.0",
            "obligation_source": "skill-lib action-calibration rule identification: context ID and prediction signature",
            "cases": [{"id": "distinct-contexts-same-signature",
                       "requirement": "Retain two discovery IDs and count their identical predictions and observation once.",
                       "environment": {"argv": ["identify_rules.py", "-"], "cwd": "/work", "files": {},
                                       "stdin_hex": json.dumps(study).encode("ascii").hex()},
                       "expected": {"exit_code": 0, "stdout_hex": stdout.hex(), "stderr_hex": "",
                                    "effects": ["read:stdin", "write:stdout", "flush:stdout", "flush:stderr", "exit"]}}]}


def qualify_scorer(stack: Path, uchc: Path, ucns: Path, edcm: Path, source: str) -> dict:
    """Run Stack's pinned interpreting checker. Return its evidence, including counterexamples."""
    roots = [str(Path(path).resolve()) for path in (uchc, ucns, edcm)]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        contract = work / "contract.json"
        program = work / "identify_rules.py"
        program.write_bytes(source.encode("utf-8"))
        contract.write_bytes(json.dumps(_contract(), ensure_ascii=True).encode("ascii"))
        try:
            # Use committed instrument bytes even when the operator has another branch checked out.
            archive = subprocess.run(["git", "-C", str(stack), "archive", "--format=zip", STACK, INSTRUMENT],
                                     capture_output=True, check=True)
            with ZipFile(BytesIO(archive.stdout)) as snapshot:
                snapshot.extractall(work)
            command = [sys.executable, "-E", "-s", "-S", "-B", "-m", "research.edcm.python_contracts",
                       "check-program", "--contract", str(contract), "--program", str(program),
                       "--uchc", roots[0], "--ucns", roots[1], "--edcm", roots[2]]
            checked = subprocess.run(command, cwd=work, capture_output=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ValueError(f"qualification setup unavailable: {exc}") from exc
        try:
            receipt = json.loads(checked.stdout)
        except ValueError as exc:
            raise ValueError(f"checker produced no JSON receipt (exit {checked.returncode})") from exc
        standing = receipt.get("standing")
        if standing in ("UNRESOLVED", "ERROR"):
            details = [row.get("reason") for row in receipt.get("cases", []) if row.get("reason")]
            raise ValueError(receipt.get("reason") or ", ".join(details) or "unresolved program")
        if (standing, checked.returncode) not in (("PASS", 0), ("FAIL", 1)):
            raise ValueError("inconsistent checker exit and standing")
        if (receipt.get("program_sha256") != sha256(program.read_bytes()).hexdigest()
                or receipt.get("contract_sha256") != sha256(contract.read_bytes()).hexdigest()):
            raise ValueError("checker receipt does not identify the supplied program and contract")
        return {**receipt, "stack_revision": STACK}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stack", "uchc", "ucns", "edcm"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        root = catalog_root()
        source = SkillAssets(root, SkillCatalog(root)).read_file("action-calibration", ASSET)["text"]
        receipt = qualify_scorer(args.stack, args.uchc, args.ucns, args.edcm, source)
    except (ValueError, OSError) as exc:
        print(json.dumps({"standing": "UNRESOLVED", "reason": str(exc)}))
        return 2
    print(json.dumps(receipt, ensure_ascii=True))
    return int(receipt["standing"] == "FAIL")


if __name__ == "__main__":
    sys.exit(main())
# ratios: loc_comments=87:4 imports_exports=12:2 calls_definitions=30:3
