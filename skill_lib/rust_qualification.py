# ratios: loc_comments=279:21 imports_exports=16:2 calls_definitions=158:21
"""Replay the pinned Stack scalar-JSON scorer in native Rust and both Pythons.

Run ``python -m skill_lib.rust_qualification --stack STACK --uchc UCHC --ucns UCNS``
with clean checkouts at the revisions in PINS, Rust/Cargo 1.85.0, and local
pip/setuptools/wheel for the archived UCNS package. Only the
byte-pinned installed scorer and fixed negative controls are executable. The
independently declared process cases are shared with the EDCM interpreter lane.
Native process capture observes stdout, stderr and exit status, not an effect
ledger. Unsupported input/profile or unavailable setup is UNRESOLVED, not PASS.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile


PINS = {
    "stack": "3b724dfe31ea6af90d6ca09e51ed17dedc1d86be",
    "uchc": "1033b382df599539befe8838f391a66645b93630",
    "ucns": "1edfa593ae9d8c9ad394b5462638bcc717f99fbd",
}
SOURCE_OWNER = "32aea61b19aca6c432ac0aa9ff3d5951b1b0eadf"
SOURCE_SHA256 = "6a160a7a96a0eb4d94b366a7de596468b57d05cda5060d1d1cd449f1af18f4da"
ARCHIVES = {"stack": "research/rust-gonol", "uchc": "shared", "ucns": "src"}
PROCESS_FIELDS = ("exit_code", "stdout_hex", "stderr_hex")
LANES = {"cpython", "native_rust", "reverse_python"}
DOMAIN_CONTROLS = {"lone-surrogate", "NaN", "Infinity", "-Infinity", "1e400", "depth-101"}
REFUSAL_PREFIX = b"Invalid study: outside scalar JSON profile:"
DECISIVE_CASE = "ambiguous-discovery"


def _snapshot(name, root, destination):
    """Resolve the exact clean Git root, then import only pinned tracked bytes."""
    path = Path(root).resolve(strict=True)
    def git(*args):
        return subprocess.check_output(["git", "-C", str(path), *args], stderr=subprocess.PIPE)
    if Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() != path:
        raise ValueError(f"{name}: an exact repository root is required")
    if git("rev-parse", "HEAD").decode().strip() != PINS[name]:
        raise ValueError(f"{name}: requires revision {PINS[name]}")
    if git("status", "--porcelain", "--untracked-files=normal"):
        raise ValueError(f"{name}: requires a clean checkout")
    destination.mkdir()
    files = (ARCHIVES[name], "pyproject.toml", "README.md", "LICENSE", "MANIFEST.in") if name == "ucns" else (ARCHIVES[name],)
    with ZipFile(BytesIO(git("archive", "--format=zip", PINS[name], *files))) as snapshot:
        snapshot.extractall(destination)


def _install_ucns(work, environment):
    """Build the verified source locally so UCHC resolves actual package metadata."""
    command = [sys.executable, "-m", "pip", "install", "--no-build-isolation", "--no-deps",
               "--no-compile", "--disable-pip-version-check", "--no-index",
               "--target", str(work / "native-libs"), str(work / "ucns")]
    subprocess.run(command, env=environment, cwd=work, check=True, capture_output=True)
    source = work / "ucns/src/ucns"
    target = work / "native-libs/ucns"
    for path in source.rglob("*.py"):
        if (target / path.relative_to(source)).read_bytes() != path.read_bytes():
            raise ValueError("installed UCNS source differs from its pinned archive")


def _tools():
    environment = dict(os.environ)
    for key in ("PYTHONPATH", "PYTHONHOME", "RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS",
                "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER"):
        environment.pop(key, None)
    for name, prefix in (("cargo", "cargo 1.85.0 "), ("rustc", "rustc 1.85.0 ")):
        binary = shutil.which(name)
        if binary is None:
            raise ValueError(f"{name} 1.85.0 unavailable on PATH")
        version = subprocess.check_output([binary, "--version"], text=True).strip()
        if not version.startswith(prefix):
            raise ValueError(f"{name}: requires 1.85.0, observed {version}")
        environment[name.upper()] = binary
    return environment


def _program_bytes(source):
    raw = source.encode("utf-8") if isinstance(source, str) else source
    if type(raw) is not bytes or sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("source outside the pinned Stack scalar-JSON scorer profile")
    return raw


def _contract_bytes(contract):
    if not isinstance(contract, dict) or contract.get("schema") != "the-interdependency.python-program-contract" or contract.get("version") != "1.0.0":
        raise ValueError("unsupported independent process contract schema/version")
    cases = contract.get("cases")
    if not isinstance(cases, list) or len(cases) < 2:
        raise ValueError("qualification needs the decisive and an unaffected contract case")
    identifiers = set()
    for case in cases:
        if type(case) is not dict or type(case.get("id")) is not str or not case["id"] or case["id"] in identifiers:
            raise ValueError("required process cases have distinct nonempty IDs")
        identifiers.add(case["id"])
        env = case.get("environment", {})
        if not isinstance(env, dict) or env.get("argv") != ["identify_rules.py", "-"] or env.get("files") != {} or env.get("cwd") != "/work":
            raise ValueError(f"{case['id']}: native adapter admits the frozen stdin-only process cases")
        expected = case.get("expected", {})
        if type(expected) is not dict or type(expected.get("exit_code")) is not int or not 0 <= expected["exit_code"] <= 255:
            raise ValueError(f"{case['id']}: expected process exit code missing or invalid")
        for field, value in (("stdin_hex", env.get("stdin_hex")), ("stdout_hex", expected.get("stdout_hex")), ("stderr_hex", expected.get("stderr_hex"))):
            if type(value) is not str or bytes.fromhex(value).hex() != value:
                raise ValueError(f"{case['id']}: malformed {field}")
    if DECISIVE_CASE not in identifiers:
        raise ValueError(f"qualification needs the {DECISIVE_CASE} case for its fixed decision control")
    return json.dumps(contract, ensure_ascii=True, allow_nan=False).encode("ascii")


def _observe(command, directory, raw):
    # Absolute executables, scratch cwd, stdin only, and no forge on executable PATH.
    environment = dict(os.environ, PATH=str(directory))
    environment.pop("PYTHONPATH", None)
    result = subprocess.run([*command, "-"], input=raw, cwd=directory, env=environment,
                            capture_output=True, timeout=15)
    return {"exit_code": result.returncode, "stdout_hex": result.stdout.hex(), "stderr_hex": result.stderr.hex()}


def _native_observations(observed):
    if not isinstance(observed, dict) or set(observed) != LANES:
        raise ValueError("native receipt is missing a process lane")
    for value in observed.values():
        if type(value) is not dict or set(value) != set(PROCESS_FIELDS) or type(value["exit_code"]) is not int:
            raise ValueError("native receipt has an invalid process observation")
        if any(type(value[field]) is not str or bytes.fromhex(value[field]).hex() != value[field]
               for field in ("stdout_hex", "stderr_hex")):
            raise ValueError("native receipt has invalid observed bytes")
    return observed


def _case_row(case, observed):
    expected = {field: case["expected"][field] for field in PROCESS_FIELDS}
    _native_observations(observed)
    differences = {name: [field for field in PROCESS_FIELDS if value[field] != expected[field]]
                   for name, value in observed.items()}
    refused = [name for name, value in observed.items() if name != "cpython" and value["exit_code"] == 2
               and bytes.fromhex(value["stderr_hex"]).startswith(REFUSAL_PREFIX)]
    # A refusal is not itself a counterexample and must not conceal one
    # independently observed in any other lane.
    standing = ("FAIL" if any(fields for name, fields in differences.items() if name not in refused)
                else "UNRESOLVED" if refused else "PASS")
    return {"id": case["id"], "requirement": case.get("requirement"), "expected": expected,
            "observed": observed, "differences": differences, "refused_lanes": refused, "standing": standing}


def _case_observations(cases, commands, work):
    return [_case_row(case, {name: _observe(command, work, bytes.fromhex(case["environment"]["stdin_hex"]))
                             for name, command in commands.items()}) for case in cases]


def _mutation_result(cases, rows, same_variant):
    detected = [row["id"] for row in rows if row["standing"] == "FAIL"]
    unaffected = [row["id"] for row in rows if row["standing"] == "PASS"]
    all_agree = all(row["observed"]["native_rust"] == row["observed"]["reverse_python"] == row["observed"]["cpython"]
                    for row in rows)
    sensitivity = (same_variant and all_agree and detected == [DECISIVE_CASE] and
                   len(unaffected) == len(cases) - 1 and bool(unaffected))
    standing = "UNRESOLVED" if any(row["standing"] == "UNRESOLVED" for row in rows) else "PASS" if sensitivity else "FAIL"
    return {"standing": standing, "detected": detected, "unaffected": unaffected, "all_lanes_agree": all_agree}


def _domain_control(observed):
    _native_observations(observed)
    explicit = all(value["exit_code"] == 2 and not value["stdout_hex"] and bytes.fromhex(value["stderr_hex"]).startswith(REFUSAL_PREFIX)
                   for lane, value in observed.items() if lane != "cpython")
    return explicit and observed["cpython"]["exit_code"] in (0, 1, 3)


def _aggregate(rows, mutation, boundary, fixed):
    statuses = {row["standing"] for row in rows} | {mutation["standing"]}
    controls = all(row["refused"] for row in boundary.values()) and all(row["refused"] for row in fixed.values())
    return "FAIL" if "FAIL" in statuses or not controls else "PASS" if statuses == {"PASS"} else "UNRESOLVED"


def _receipt_rows(rows, cases):
    if (not isinstance(rows, list) or len(rows) != len(cases) or
            any(not isinstance(row, dict) or row != _case_row(case, row.get("observed"))
                for row, case in zip(rows, cases, strict=True))):
        raise ValueError("native receipt does not match exact expected, observed and ordered process cases")


def _digest(value):
    return isinstance(value, str) and len(value) == 64 and bytes.fromhex(value).hex() == value


def _source_identities(value):
    return (isinstance(value, dict) and all(_digest(value.get(key)) for key in
            ("rust_source_sha256", "physical_receipt", "reverse_python_sha256")) and
            value.get("reforward_matches_rust") is True)


def _validate_report(report, identity, contract):
    if not isinstance(report, dict) or any(report.get(key) != value for key, value in identity.items()):
        raise ValueError("native receipt does not identify exact source, contract and producers")
    cases = contract["cases"]
    if not _source_identities(report.get("source_identities")):
        raise ValueError("native receipt lacks UCHC reconstruction or reverse-source identities")
    _receipt_rows(report.get("cases"), cases)
    mutation = report.get("mutation")
    if not isinstance(mutation, dict) or mutation.get("slot") != "decision" or mutation.get("origins") != ["python", "rust"] or type(mutation.get("same_rust_variant")) is not bool:
        raise ValueError("native receipt does not identify the registered decision control")
    if (not _source_identities(mutation.get("source_identities")) or not _digest(mutation.get("mutated_python_sha256")) or
            mutation["mutated_python_sha256"] == report["program_sha256"] or
            any(mutation["source_identities"][key] == report["source_identities"][key] for key in
                ("rust_source_sha256", "physical_receipt", "reverse_python_sha256"))):
        raise ValueError("native receipt lacks distinct reconstructed mutation identities")
    _receipt_rows(mutation.get("cases"), cases)
    if any(mutation.get(key) != value for key, value in _mutation_result(cases, mutation["cases"], mutation["same_rust_variant"]).items()):
        raise ValueError("native receipt contradicts observed decision-control sensitivity")
    boundary, fixed = report.get("domain_refusals"), report.get("fixed_source_refusals")
    if (not isinstance(boundary, dict) or set(boundary) != DOMAIN_CONTROLS or
            any(not _digest(row.get("input_sha256")) or type(row.get("refused")) is not bool or
                row["refused"] != _domain_control(row["observed"]) for row in boundary.values()) or
            not isinstance(fixed, dict) or set(fixed) != {"python_signature_count", "rust_signature_count"} or
            any(type(row.get("refused")) is not bool or not row.get("reason") for row in fixed.values())):
        raise ValueError("native receipt does not preserve the registered refusal controls")
    if report.get("standing") != _aggregate(report["cases"], mutation, boundary, fixed):
        raise ValueError("native receipt aggregate standing contradicts observed results")
    return report


def _fixed_refusal(translator, text, before, after, forge):
    changed = forge.replace_once(text, before, after)
    try:
        translator(changed)
    except ValueError as error:
        return {"refused": True, "reason": str(error)}
    return {"refused": False, "reason": "unsupported fixed-skeleton source edit was admitted"}


def _replay(work_directory):
    """Internal isolated worker; load the producer from freshly archived bytes only."""
    work = Path(work_directory)
    sys.path[:0] = [str(work / "stack" / ARCHIVES["stack"]),
                    str(work / "uchc" / ARCHIVES["uchc"]), str(work / "native-libs")]
    import qualify_program as forge
    if forge.OWNER_REVISION != SOURCE_OWNER or forge.PYTHON_HASH != SOURCE_SHA256:
        raise ValueError("Stack forge owner identity disagrees with skill-lib pin")
    raw = _program_bytes((work / "identify_rules.py").read_bytes())
    source = raw.decode("utf-8")
    contract_raw = (work / "contract.json").read_bytes()
    contract = json.loads(contract_raw)
    if _contract_bytes(contract) != contract_raw:
        raise ValueError("shared contract changed during replay")
    cases = contract["cases"]
    rust = forge.python_to_rust(source)
    baseline = work / "baseline"
    native, reverse, identities = forge.build_targets(baseline, rust, work / "target")
    owner = [sys.executable, "-I", str(work / "identify_rules.py")]
    commands = {"cpython": owner, "native_rust": native, "reverse_python": reverse}
    rows = _case_observations(cases, commands, baseline)

    boundary = {}
    for name, payload in forge.out_of_profile_studies():
        observations = {lane: _observe(command, baseline, payload) for lane, command in commands.items()}
        boundary[name] = {"input_sha256": sha256(payload).hexdigest(), "observed": observations,
                          "refused": _domain_control(observations)}
    fixed = {"python_signature_count": _fixed_refusal(forge.python_to_rust, source,
              '"discovery_signatures": len(signatures)', '"discovery_signatures": len(discovery)', forge),
             "rust_signature_count": _fixed_refusal(forge.rust_to_python, rust,
              '"discovery_signatures": signatures.len()', '"discovery_signatures": discovery.len()', forge)}

    # The same mutation, admitted in either source language, must change exactly
    # the specified independently expected case and preserve its negative control.
    mutant_python = forge.replace_once(source, *forge.PYTHON_EDITS["decision"])
    mutant_rust = forge.replace_once(rust, *forge.RUST_EDITS["decision"])
    same_variant = forge.python_to_rust(mutant_python) == mutant_rust
    mutant_path = work / "mutated.py"
    mutant_path.write_bytes(mutant_python.encode("utf-8"))
    mutant_work = work / "decision"
    mutated_native, mutated_reverse, mutated_ids = forge.build_targets(mutant_work, mutant_rust, work / "target")
    mutation_rows = _case_observations(cases, {"cpython": [sys.executable, "-I", str(mutant_path)],
                                             "native_rust": mutated_native, "reverse_python": mutated_reverse}, mutant_work)
    mutation = {**_mutation_result(cases, mutation_rows, same_variant), "slot": "decision", "origins": ["python", "rust"],
                "same_rust_variant": same_variant, "mutated_python_sha256": sha256(mutant_python.encode("utf-8")).hexdigest(),
                "source_identities": mutated_ids, "cases": mutation_rows}
    report = {"standing": _aggregate(rows, mutation, boundary, fixed), "program_sha256": sha256(raw).hexdigest(),
              "contract_sha256": sha256(contract_raw).hexdigest(), "source_owner_revision": SOURCE_OWNER,
              "producer_revisions": PINS, "python_version": sys.version.split()[0],
              "cargo": subprocess.check_output([os.environ["CARGO"], "--version"], text=True).strip(),
              "rustc": subprocess.check_output([os.environ["RUSTC"], "--version"], text=True).strip(),
              "scope": "frozen scalar JSON scorer; native stdout/stderr bytes and exit status, no effect ledger",
              "source_identities": identities, "cases": rows, "mutation": mutation,
              "domain_refusals": boundary, "fixed_source_refusals": fixed}
    print(json.dumps(report, ensure_ascii=True, allow_nan=False))


def qualify_rust(stack, uchc, ucns, contract=None, *, source=None):
    """Evaluate shared obligations in three isolated fixed native processes.

    No caller-provided source is executed unless it matches the exact owner
    digest. Contract cases are process inputs; no caller command is executed.
    """
    identity = {"producer_revisions": PINS, "source_owner_revision": SOURCE_OWNER}
    try:
        if contract is None:
            from .qualification import _contract
            contract = _contract()
        if source is None:
            from .mcp_assets import SkillAssets
            from .mcp_catalog import SkillCatalog
            from .mcp_data import catalog_root
            root = catalog_root()
            source = SkillAssets(root, SkillCatalog(root)).read_file("action-calibration", "scripts/identify_rules.py")["text"]
        raw = _program_bytes(source)
        contract_raw = _contract_bytes(contract)
        identity.update(program_sha256=sha256(raw).hexdigest(), contract_sha256=sha256(contract_raw).hexdigest())
        environment = _tools()
        with tempfile.TemporaryDirectory(prefix="skill-lib-rust-") as temp:
            work = Path(temp)
            for name, root in zip(("stack", "uchc", "ucns"), (stack, uchc, ucns), strict=True):
                _snapshot(name, root, work / name)
            _install_ucns(work, environment)
            (work / "identify_rules.py").write_bytes(raw)
            (work / "contract.json").write_bytes(contract_raw)
            command = [sys.executable, "-I", "-S", "-B", "-c",
                       "import runpy, sys; runpy.run_path(sys.argv[1])['_replay'](sys.argv[2])",
                       str(Path(__file__).resolve()), str(work)]
            checked = subprocess.run(command, cwd=work, env=environment, capture_output=True)
        if checked.returncode:
            raise ValueError("native replay unavailable: " + checked.stderr.decode("utf-8", "replace")[-2000:])
        try:
            return _validate_report(json.loads(checked.stdout), identity, contract)
        except (ValueError, TypeError, AttributeError, KeyError) as error:
            return {**identity, "standing": "ERROR", "reason": f"inconsistent isolated worker receipt: {error}", "cases": []}
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        return {**identity, "standing": "UNRESOLVED", "reason": str(error), "cases": []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in PINS:
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    report = qualify_rust(args.stack, args.uchc, args.ucns)
    print(json.dumps(report, ensure_ascii=True))
    return {"PASS": 0, "FAIL": 1}.get(report["standing"], 2)


if __name__ == "__main__":
    sys.exit(main())
# ratios: loc_comments=279:21 imports_exports=16:2 calls_definitions=158:21
