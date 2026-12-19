# ratios: loc_comments=128:34 imports_exports=11:3 calls_definitions=62:9
"""Bind an installed skill's declared qualification to independently witnessed behavior.

Run python -m skill_lib.skill_qualification rule-scorer/1 --python-roots
STACK UCHC UCNS EDCM --rust-roots STACK UCHC UCNS. Only registered profiles
and operator-configured, pinned checkouts are admitted. The Markdown mapping
is declarative; it is not a general English compiler. Results are finite
qualification evidence, not universal proof or native effect instrumentation.
"""
# === MODULE_BUILD ===
# id: skill_lib_skill_qualification
#   module_name: skill_lib.skill_qualification
#   module_kind: adapter
#   summary: Bind native geometry and retained Rust lanes to the same packaged skill obligations.
#   owner: The-Interdependency/skill-lib
#   public_surface: qualify_skill, bind_markdown
#   internal_surface: _python_lane, _bind_lane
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
# id: scorer_qualification_lanes_bound
#   given: packaged scorer and exact Markdown requirement anchors
#   when: the registered profile runs
#   then: native geometry and Rust translation independently meet the same obligations and decisive controls before qualification passes
# === END CONTRACTS ===

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from .mcp_assets import SkillAssets
from .mcp_catalog import SkillCatalog
from .mcp_data import catalog_root
from .qualification import _contract, qualify_native_contract

PROFILE = "rule-scorer/1"
SKILL = "action-calibration"
MARKDOWN = "references/rule-identification.md"
SOURCE = "scripts/identify_rules.py"


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate declaration field: {key}")
        result[key] = value
    return result


def bind_markdown(asset, contract, profile):
    """Reconcile native JSON-compatible frontmatter with exact, unique prose anchors."""
    text = asset["text"]
    digest = sha256(text.encode("utf-8")).hexdigest()
    if digest != asset["sha256"]:
        raise ValueError("Markdown source digest mismatch")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("missing qualification frontmatter")
    raw, body = text[4:].split("\n---\n", 1)
    declaration = json.loads(raw, object_pairs_hook=_unique)
    if not isinstance(declaration, dict) or set(declaration) != {"qualification"}:
        raise ValueError("expected qualification frontmatter")
    mapping = declaration["qualification"]
    if not isinstance(mapping, dict) or set(mapping) != {"profile", "requirements"} or mapping["profile"] != profile:
        raise ValueError("Markdown qualification profile mismatch")
    requirements = mapping["requirements"]
    if not isinstance(requirements, list) or not requirements:
        raise ValueError("empty qualification requirements")
    identifiers, cases, excerpts, bindings = set(), set(), set(), []
    for row in requirements:
        if (not isinstance(row, dict) or set(row) != {"id", "case", "excerpt"}
                or any(not isinstance(row[k], str) or not row[k].strip() for k in row)):
            raise ValueError("invalid qualification requirement")
        if (row["id"] in identifiers or row["case"] in cases or row["excerpt"] in excerpts
                or body.count(row["excerpt"]) != 1):
            raise ValueError("ambiguous requirement, case or Markdown source anchor")
        identifiers.add(row["id"])
        cases.add(row["case"])
        excerpts.add(row["excerpt"])
        line = body[:body.index(row["excerpt"])].count("\n") + raw.count("\n") + 4
        bindings.append({**row, "source_line": line})
    contract_ids = [case["id"] for case in contract["cases"]]
    if [row["case"] for row in bindings] != contract_ids:
        raise ValueError("Markdown requirements do not identify the exact ordered contract cases")
    if [row["excerpt"] for row in bindings] != [case["requirement"] for case in contract["cases"]]:
        raise ValueError("Markdown requirements do not match the independently reviewed contract statements")
    return {"skill": asset["name"], "path": asset["path"], "sha256": digest,
            "convention": "markdown.yaml-frontmatter", "profile": profile,
            "requirements": bindings, "standing": "PASS", "execution": "not-applicable"}


def _python_lane(roots, source, contract):
    baseline = _run_lane(lambda: qualify_native_contract(roots, source, contract, source_name="identify_rules.py"))
    before, after = '"discovery_signatures": len(signatures)', '"discovery_signatures": len(discovery)'
    if source.count(before) != 1:
        raise ValueError("fixed Python signature-count control unavailable")
    defect = _run_lane(lambda: qualify_native_contract(roots, source.replace(before, after), contract, source_name="identify_rules.py"))
    expected = {"distinct-contexts-same-signature": "FAIL", "distinct-signatures": "PASS", "ambiguous-discovery": "PASS"}
    observed = {row["id"]: row["standing"] for row in defect.get("cases", [])}
    control = {"expected": expected, "observed": observed,
               "standing": ("UNRESOLVED" if defect["standing"] == "UNRESOLVED" else
                            "PASS" if defect["standing"] == "FAIL" and expected == observed else "FAIL"),
               "receipt": defect}
    return {"standing": _combine_standings(baseline["standing"], control["standing"]),
            "baseline": baseline, "signature_count_control": control,
            "program_sha256": sha256(source.encode("utf-8")).hexdigest(),
            "contract_sha256": _contract_digest(contract)}


def _contract_digest(contract):
    return sha256(json.dumps(contract, ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


def _combine_standings(*statuses):
    return "FAIL" if "FAIL" in statuses else "PASS" if set(statuses) == {"PASS"} else "UNRESOLVED"


def _bind_lane(report, program_sha256, contract_sha256):
    """Bind the adapter's verified receipt to the same source and obligation identities."""
    if report.get("standing") in ("PASS", "FAIL") and (
            report.get("program_sha256") != program_sha256 or report.get("contract_sha256") != contract_sha256):
        return {"standing": "UNRESOLVED", "hmmm": "lane evidence does not identify this program and contract"}
    return report


def _run_lane(run):
    """A setup or unsupported observation remains unresolved, never a passing lane."""
    try:
        return run()
    except (OSError, ValueError) as error:
        return {"standing": "UNRESOLVED", "hmmm": str(error)}


def qualify_skill(profile, python_roots, rust_roots, *, assets=None):
    """Run one registered profile; callers cannot select code, commands or expected results."""
    if profile != PROFILE:
        raise ValueError(f"unregistered qualification profile: {profile}")
    if assets is None:
        root = catalog_root()
        assets = SkillAssets(root, SkillCatalog(root))
    contract = _contract()
    program = assets.read_file(SKILL, SOURCE)
    declaration = bind_markdown(assets.read_file(SKILL, MARKDOWN), contract, profile)
    source = program["text"]
    if sha256(source.encode("utf-8")).hexdigest() != program["sha256"]:
        raise ValueError("program source digest mismatch")
    from .rust_qualification import qualify_rust

    python = _run_lane(lambda: _python_lane(python_roots, source, contract))
    rust = _run_lane(lambda: qualify_rust(*rust_roots, contract, source=source))
    digest = _contract_digest(contract)
    python = _bind_lane(python, program["sha256"], digest)
    rust = _bind_lane(rust, program["sha256"], digest)
    standing = _combine_standings(python["standing"], rust["standing"])
    return {"schema": "the-interdependency.skill-qualification", "version": "1.0.0",
            "profile": profile, "standing": standing, "markdown": declaration,
            "program": {"skill": SKILL, "path": SOURCE, "sha256": program["sha256"]},
            "contract_sha256": digest,
            "lanes": {"python-edcm": python, "native-translation": rust},
            "hmmm": ["Qualification is bounded to the declared scalar JSON profile and selected cases.",
                     "Markdown is explicitly mapped, not interpreted as arbitrary English.",
                     "The native geometry lane observes declared process effects through explicit adapters.",
                     "Rust compilation is separate compatibility evidence, not geometric runtime evidence."]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=(PROFILE,))
    parser.add_argument("--python-roots", required=True, type=Path, nargs=4, metavar=("STACK", "UCHC", "UCNS", "EDCM"))
    parser.add_argument("--rust-roots", required=True, type=Path, nargs=3, metavar=("STACK", "UCHC", "UCNS"))
    args = parser.parse_args(argv)
    result = _run_lane(lambda: qualify_skill(args.profile, args.python_roots, args.rust_roots))
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return {"PASS": 0, "FAIL": 1}.get(result["standing"], 2)


if __name__ == "__main__":
    sys.exit(main())
# ratios: loc_comments=128:34 imports_exports=11:3 calls_definitions=62:9
