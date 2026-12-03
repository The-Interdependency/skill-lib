# ratios: loc_comments=100:12 imports_exports=4:2 calls_definitions=45:5
"""Compare fixed candidate rules against externally observed, named outcomes.

Run from the repository root:
    python action-calibration/scripts/identify_rules.py action-calibration/examples/rule-identification.json

Pass '-' to read a UTF-8 JSON study from stdin. Case IDs identify experimental contexts.
The caller supplies the predictions, observations and independence of held-out
contexts, fresh holdouts and tests of rules outside the declared family.
A repeated observation within its split must agree with its original.
Exit codes: 0 identified within the declared family, 1 falsified, 2 invalid
input, 3 unresolved. The helper never selects a winner using validation data.
"""
import argparse
import json
from pathlib import Path
import sys


def _names(value, label):
    if (not isinstance(value, list) or not value
            or any(not isinstance(name, str) or not name.strip() for name in value)
            or len(set(value)) != len(value)):
        raise ValueError(f"{label} must be a nonempty list of distinct names")
    return value


def _survivors(hypotheses, cases):
    return [name for name in hypotheses
            if all(case["predictions"][name] == case["observed"] for case in cases)]


def identify(study):
    """Score discovery and validation separately. Raise ValueError for an invalid study."""
    if not isinstance(study, dict):
        raise ValueError("expected a study object")
    hypotheses = _names(study.get("hypotheses"), "hypotheses")
    outcomes = set(_names(study.get("outcomes"), "outcomes"))
    cases = study.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a nonempty list")
    unique = {}
    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("each case must be an object")
        key, split = case.get("id"), case.get("split")
        if not isinstance(key, str) or not key.strip() or split not in ("discovery", "validation"):
            raise ValueError("each case needs an id and discovery or validation split")
        predictions = case.get("predictions")
        if not isinstance(predictions, dict) or set(predictions) != set(hypotheses):
            raise ValueError(f"{key}: require one prediction per declared hypothesis")
        for value in [case.get("observed"), *predictions.values()]:
            if not isinstance(value, str) or value not in outcomes:
                raise ValueError(f"{key}: observations and predictions must use declared outcome labels")
        if key in unique:
            earlier = unique[key]
            if earlier["split"] != split:
                raise ValueError(f"{key}: a context cannot be both discovery and validation")
            if earlier["predictions"] != predictions or earlier["observed"] != case["observed"]:
                raise ValueError(f"{key}: conflicting repeat")
        unique[key] = case

    discovery = [c for c in unique.values() if c["split"] == "discovery"]
    validation = [c for c in unique.values() if c["split"] == "validation"]
    if not discovery:
        raise ValueError("at least one discovery case is required")
    candidates = hypotheses
    trace = []
    for case in discovery:
        survivors = []
        eliminated = []
        for name in candidates:
            if case["predictions"][name] == case["observed"]:
                survivors.append(name)
            else:
                eliminated.append(name)
        candidates = survivors
        trace.append({"case": case["id"], "remaining": len(candidates), "eliminated": eliminated})
    all_discovery = [c for c in cases if c["split"] == "discovery"]
    # Distinct IDs can still present exactly the same evidence to this scorer.
    signatures = {(tuple(c["predictions"][name] for name in hypotheses), c["observed"]): c for c in discovery}
    repeat_invariant = candidates == _survivors(hypotheses, all_discovery) == _survivors(hypotheses, signatures.values())
    failures = [{"case": c["id"], "hypothesis": name, "predicted": c["predictions"][name], "observed": c["observed"]}
                for c in validation for name in candidates if c["predictions"][name] != c["observed"]]
    remaining = _survivors(candidates, validation)
    if not candidates:
        status, reason = "FALSIFIED", "No candidate fits discovery."
    elif not remaining:
        status, reason = "FALSIFIED", "Validation contradicted every discovery survivor."
    elif len(hypotheses) == 1:
        status, reason = "UNRESOLVED", "The sole declared rule fits, but no rival was tested."
    elif len(candidates) > 1:
        status, reason = "UNRESOLVED", "Discovery did not distinguish a single candidate."
    elif not validation:
        status, reason = "UNRESOLVED", "No held-out observations were supplied."
    else:
        status, reason = "IDENTIFIED", "One discovery candidate matched all held-out observations."
    return {"status": status, "reason": reason, "discovery_trace": trace,
            "discovery_survivors": candidates, "validation_survivors": remaining,
            "validation_failures": failures, "discovery_observations": len(all_discovery),
            "discovery_contexts": len(discovery), "discovery_signatures": len(signatures),
            "validation_contexts": len(validation), "repeat_invariant": repeat_invariant}


def _unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("study", help="JSON study path, or '-' for stdin")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.study == "-" else Path(args.study).read_bytes()
        report = identify(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_fields))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Invalid study: {exc}\n")
    sys.stdout.buffer.write((json.dumps(report, indent=2) + "\n").encode("ascii"))
    return {"IDENTIFIED": 0, "FALSIFIED": 1, "UNRESOLVED": 3}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
# ratios: loc_comments=100:12 imports_exports=4:2 calls_definitions=45:5
