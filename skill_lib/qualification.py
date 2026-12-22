# ratios: loc_comments=240:43 imports_exports=13:4 calls_definitions=95:10
"""Check bounded Python programs against separately authored process obligations.

`qualify_python_contract` preserves the historical interpreted API.
`qualify_native_contract` and the fixed packaged scorer use the pinned Stack
source-sensitive native geometry runtime. Neither path executes target source
as a host Python program.
"""
# === MODULE_BUILD ===
# id: skill_lib_qualification
#   module_name: skill_lib.qualification
#   module_kind: adapter
#   summary: Keep native qualification explicit while retaining historical interpreted execution.
#   owner: The-Interdependency/skill-lib
#   public_surface: qualify_python_contract, qualify_native_contract, qualify_scorer
#   internal_surface: _qualify_contract, _validate_receipt
#   auth_boundary: none
#   storage_boundary: read
#   network_boundary: none
#   user_data_boundary: read
#   admin_only: false
#   tests: hmmm; direct baseline, mutation and receipt rejection evidence accompany publication
#   rollout: active registered scorer profile consumes exact native publication
#   rollback: explicit historical API remains separately callable; no implicit fallback
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: scorer_execution_profile_bound
#   given: program bytes, independent process obligations and pinned local producer checkouts
#   when: a qualification path is selected
#   then: only its exact execution profile and complete linked observations are accepted; unavailable native construction never falls back to the historical interpreter
# === END CONTRACTS ===

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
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
NATIVE_STACK = "6aae5ca15b380fe3a5b34b456bc2070fedd4bd6a"
NATIVE_EXECUTION = "native-geometry-source-v5"
NATIVE_PROFILE = {
    "source": "stack.native-python-source/3",
    "values": "stack.native-python-values/4",
    "reducer": "stack.native-python-reduction/5",
    "geometry": "uchc.ordinal-halving/1",
    "adapters": "edcm.program-adapters/1",
    "source_encoding": "utf-8-sig",
    "limits": {
        "source_scalars": 65536,
        "reduction_steps": 200000,
        "call_depth": 64,
        "active_reduction_depth": 64,
        "value_observation_depth": 256,
        "collection_items": 4096,
        "scalar_items": 16384,
        "heap_objects": 4096,
        "heap_slots": 32768,
        "constructed_ray_units": 134217728
    },
    "producer_commits": {
        "uchc": "fbeefb61b353d6d314e4084fe976862880e16b1a",
        "ucns": "f0d9dd4e111b6e15943e65019d084a353bbb8711",
        "edcm": "39a8bbe49560291c516dc79ae84984eb80b029c6"
    },
    "delegated_operations": [
        "argparse",
        "json.loads",
        "json.dumps",
        "str.encode",
        "bytes.decode"
    ]
}


def _case(identifier, requirement, study, expected, exit_code=0):
    """Construct a process obligation from independently specified values."""
    stdout = (json.dumps(expected, indent=2) + "\n").encode("ascii")
    return {"id": identifier, "requirement": requirement,
            "environment": {"argv": ["identify_rules.py", "-"], "cwd": "/work", "files": {},
                            "stdin_hex": json.dumps(study).encode("ascii").hex()},
            "expected": {"exit_code": exit_code, "stdout_hex": stdout.hex(), "stderr_hex": "",
                         "effects": ["read:stdin", "write:stdout", "flush:stdout", "flush:stderr", "exit"]}}


def _contract():
    """Specify complete reports for repeated evidence, novel evidence and ambiguity."""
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
    first, second, held = study["cases"]
    both = {**first, "predictions": {"A": "yes", "B": "yes"}}
    distinct = {**study, "cases": [both, second, held]}
    distinct_expected = {**expected,
                         "discovery_trace": [{"case": "first", "remaining": 2, "eliminated": []},
                                             {"case": "second", "remaining": 1, "eliminated": ["B"]}],
                         "discovery_signatures": 2}
    ambiguous = {**study, "cases": [both, held]}
    ambiguous_expected = {**expected, "status": "UNRESOLVED",
                          "reason": "Discovery did not distinguish a single candidate.",
                          "discovery_trace": [{"case": "first", "remaining": 2, "eliminated": []}],
                          "discovery_survivors": ["A", "B"],
                          "validation_failures": [{"case": "held", "hypothesis": "B", "predicted": "no",
                                                   "observed": "yes"}],
                          "discovery_observations": 1, "discovery_contexts": 1}
    return {"schema": "the-interdependency.python-program-contract", "version": "1.0.0",
            "obligation_source": "skill-lib action-calibration rule identification: context ID, prediction signature and holdout",
            "cases": [
                _case("distinct-contexts-same-signature",
                      "Retain two discovery IDs and count their identical predictions and observation once.",
                      study, expected),
                _case("distinct-signatures",
                      "Distinct prediction signatures remain distinct and their discovery elimination order is preserved.",
                      distinct, distinct_expected),
                _case("ambiguous-discovery",
                      "A unique validation survivor does not resolve ambiguity in discovery.",
                      ambiguous, ambiguous_expected, exit_code=3),
            ]}


def _contract_cases(contract):
    """Fail before replay if the declared observation identities are absent or ambiguous."""
    if not isinstance(contract, dict) or not isinstance(contract.get("cases"), list) or not contract["cases"]:
        raise ValueError("qualification contract requires nonempty cases")
    cases = contract["cases"]
    if any(not isinstance(case, dict) or not isinstance(case.get("id"), str) or not case["id"].strip()
           or not isinstance(case.get("requirement"), str) or not case["requirement"].strip()
           or not isinstance(case.get("expected"), dict) for case in cases):
        raise ValueError("qualification cases require an ID, requirement and expected observation")
    if len({case["id"] for case in cases}) != len(cases):
        raise ValueError("qualification contract case IDs must be unique")
    return cases


def _validate_receipt(receipt, returncode, contract, program_sha256, contract_sha256, *,
                      execution="interpreted-program-with-declared-native-library-adapters", stack_revision=STACK):
    """Require exact contract linkage, case coverage and truthful aggregate standing."""
    if not isinstance(receipt, dict):
        raise ValueError("checker receipt is not an object")
    standing = receipt.get("standing")
    if (standing, returncode) in (("UNRESOLVED", 2), ("ERROR", 2)):
        rows = receipt.get("cases", [])
        details = [row["reason"] for row in rows if isinstance(row, dict) and isinstance(row.get("reason"), str)] \
            if isinstance(rows, list) else []
        raise ValueError(receipt.get("reason") or ", ".join(details) or "unresolved program")
    if (standing, returncode) not in (("PASS", 0), ("FAIL", 1)):
        raise ValueError("inconsistent checker exit and standing")
    if (receipt.get("schema"), receipt.get("version"), receipt.get("execution")) != (
        "the-interdependency.python-program-observation", "1.0.0", execution,
    ):
        raise ValueError("unsupported checker receipt schema or execution profile")
    if (receipt.get("program_sha256") != program_sha256 or receipt.get("contract_sha256") != contract_sha256
            or receipt.get("obligation_source") != contract.get("obligation_source")
            or not isinstance(receipt.get("program_receipt"), str)
            or not re.fullmatch(r"[0-9a-f]{64}", receipt["program_receipt"])):
        raise ValueError("checker receipt does not identify the supplied program and contract")
    cases = _contract_cases(contract)
    rows = receipt.get("cases")
    if (not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows)
            or [row.get("id") for row in rows] != [case["id"] for case in cases]):
        raise ValueError("checker receipt does not cover the exact declared case sequence")
    statuses = set()
    for row, case in zip(rows, cases):
        if (row.get("requirement") != case["requirement"]
                or json.dumps(row.get("expected"), sort_keys=True) != json.dumps(case["expected"], sort_keys=True)):
            raise ValueError(f"checker case {case['id']} does not identify the supplied obligation")
        status = row.get("standing")
        if status in ("PASS", "FAIL"):
            failures = row.get("failures")
            observed = row.get("observed")
            similarity = row.get("observation_jaccard")
            if (not isinstance(failures, list) or not all(isinstance(item, str) and item for item in failures)
                    or bool(failures) != (status == "FAIL")
                    or not isinstance(observed, dict)
                    or set(observed) != {"stdout", "stderr", "exit_code", "termination", "effects", "provenance"}
                    or type(similarity) not in (int, float) or not 0 <= similarity <= 1
                    or (status == "PASS" and similarity != 1)):
                raise ValueError(f"inconsistent checker case {case['id']} observation and standing")
        elif status != "UNRESOLVED" or not isinstance(row.get("reason"), str) or not row["reason"].strip():
            raise ValueError(f"incomplete checker case {case['id']} standing")
        statuses.add(status)
    aggregate = "FAIL" if "FAIL" in statuses else "PASS" if statuses == {"PASS"} else "UNRESOLVED"
    if aggregate != standing:
        raise ValueError("checker aggregate standing is inconsistent with case observations")
    return {**receipt, "stack_revision": stack_revision}


def _qualify_contract(paths, source, contract, source_name, revision, instruments, execution, arguments=()):
    """Archive the exact operator and require its complete contract-bound receipt."""
    stack, uchc, ucns, edcm = paths
    _contract_cases(contract)
    if not isinstance(source_name, str) or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*\.py", source_name):
        raise ValueError("source_name must be a portable Python file basename")
    program_bytes = source.encode("utf-8")
    contract_bytes = json.dumps(contract, ensure_ascii=True, allow_nan=False).encode("ascii")
    roots = [str(Path(path).resolve()) for path in (uchc, ucns, edcm)]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        declaration = work / "contract.json"
        program = work / source_name
        program.write_bytes(program_bytes)
        declaration.write_bytes(contract_bytes)
        try:
            # Use committed instrument bytes even when the operator has another branch checked out.
            archive = subprocess.run(["git", "-C", str(stack), "archive", "--format=zip", revision, *instruments],
                                     capture_output=True, check=True)
            with ZipFile(BytesIO(archive.stdout)) as snapshot:
                snapshot.extractall(work)
            command = [sys.executable, "-E", "-s", "-S", "-B", "-m", "research.edcm.python_contracts",
                       "check-program", "--contract", str(declaration), "--program", str(program),
                       "--uchc", roots[0], "--ucns", roots[1], "--edcm", roots[2], *arguments]
            checked = subprocess.run(command, cwd=work, capture_output=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ValueError(f"qualification setup unavailable: {exc}") from exc
        try:
            receipt = json.loads(checked.stdout)
        except ValueError as exc:
            raise ValueError(f"checker produced no JSON receipt (exit {checked.returncode})") from exc
        return _validate_receipt(receipt, checked.returncode, contract, sha256(program_bytes).hexdigest(),
                                 sha256(contract_bytes).hexdigest(), execution=execution, stack_revision=revision)



def qualify_python_contract(paths, source: str, contract: dict, *, source_name: str = "program.py") -> dict:
    """Preserve Stack's historical pinned interpreter and complete process contract.

    Supply four checkout roots (Stack, UCHC, UCNS, EDCM), UTF-8 source text and
    the Stack process-contract JSON object. Never pass a native executable or
    command. Invalid, unavailable or refused observations raise ValueError.
    """
    return _qualify_contract(paths, source, contract, source_name, STACK, (INSTRUMENT,),
                             "interpreted-program-with-declared-native-library-adapters")


def qualify_native_contract(paths, source: str, contract: dict, *, source_name: str = "program.py") -> dict:
    """Run the declared native source/value/reducer profile without a legacy fallback."""
    if not re.fullmatch(r"[0-9a-f]{40}", NATIVE_STACK) or NATIVE_PROFILE is None:
        raise ValueError("native qualification publication identity is unresolved")
    report = _qualify_contract(paths, source, contract, source_name, NATIVE_STACK,
                               (INSTRUMENT,), NATIVE_EXECUTION,
                               ("--execution", "native-geometry"))
    return _validate_native_profile(report, len(source.removeprefix("\ufeff")))


def _validate_native_profile(report, source_occurrences):
    """Reject missing construction evidence or a substituted source/value/reducer law."""
    if json.dumps(report.get("native_profile"), sort_keys=True) != json.dumps(NATIVE_PROFILE, sort_keys=True):
        raise ValueError("unsupported native construction profile")
    keys = {"source_occurrences", "source_attachments", "reduction_steps", "heap_objects",
            "heap_slots", "constructed_ray_units", "native_state_sha256"}
    for row in report["cases"]:
        if row["standing"] not in ("PASS", "FAIL"):
            continue
        native = row.get("native_construction")
        if (not isinstance(native, dict) or set(native) != keys
                or any(type(native[key]) is not int or native[key] <= 0
                       for key in ("source_occurrences", "source_attachments", "reduction_steps"))
                or native["source_occurrences"] != source_occurrences
                or native["source_occurrences"] > NATIVE_PROFILE["limits"]["source_scalars"]
                or native["reduction_steps"] > NATIVE_PROFILE["limits"]["reduction_steps"]
                or any(type(native[key]) is not int or not 0 <= native[key] <= NATIVE_PROFILE["limits"][key]
                       for key in ("heap_objects", "heap_slots", "constructed_ray_units"))
                or not isinstance(native["native_state_sha256"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", native["native_state_sha256"])):
            raise ValueError(f"incomplete native construction evidence for {row['id']}")
    return report


def qualify_scorer(stack: Path, uchc: Path, ucns: Path, edcm: Path, source: str) -> dict:
    """Qualify the packaged scorer through the active native construction profile."""
    return qualify_native_contract((stack, uchc, ucns, edcm), source, _contract(), source_name="identify_rules.py")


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
# ratios: loc_comments=240:43 imports_exports=13:4 calls_definitions=95:10
