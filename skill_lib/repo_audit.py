# ratios: loc_comments=136:4 imports_exports=14:3 calls_definitions=59:4
"""Produce human and model views of the same commit-bound repository audit."""

from __future__ import annotations

from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit

from .audit_comparison import compare
from .audit_render import render


def _report(url, max_file_bytes, max_total_bytes):
    from pubskill_lib.checkout import public_checkout, valid_repo_url
    from pubskill_lib.function_graphs import FunctionGraphs, collect_graphs

    if not valid_repo_url(url):
        raise ValueError("expected a public HTTPS repository URL on a supported Git host")
    if min(max_file_bytes, max_total_bytes) < 1:
        raise ValueError("source byte limits must be positive")
    checkout = {"url": url, "commit": None}
    failures = []
    graphs = FunctionGraphs().report()
    calls = []
    uchc = {"required": True, "package": "uchc", "status": "not_run", "version": None,
            "files": {}, "call_index": None, "failures": []}
    collection = {"facts": [], "declarations": [], "discovery": [], "diagnostics": [],
                  "reader_runs": [], "conflicts": [], "coverage": {}, "source": {}}
    msdmd_status = "not_run"
    with ExitStack() as stack:
        try:
            root, revision = stack.enter_context(public_checkout(url))
        except Exception as exc:
            failures.append({"stage": "checkout", "error_type": type(exc).__name__,
                             "reason": f"could not acquire {url} ({getattr(exc, 'returncode', type(exc).__name__)})"})
        else:
            checkout["commit"] = revision
            parsed = urlsplit(url)
            repository = parsed.netloc.lower() + parsed.path.rstrip("/").removesuffix(".git")
            generated = repository.rsplit("/", 1)[-1] + "_msdmd.ts"
            try:
                graphs = collect_graphs(root, max_file_bytes, max_total_bytes,
                                        exclude_files={generated}, checkout=checkout)
                uchc = graphs.pop("uchc")
                calls = graphs.pop("replayed_calls")
                graphs["coverage"]["excluded_generated_outputs"] = [generated] if (root / generated).is_file() else []
            except Exception as exc:
                uchc["status"] = "failed"
                uchc["failures"].append({"stage": "source_graph", "error_type": type(exc).__name__,
                                          "reason": str(exc)})
            failures.extend(uchc["failures"])
            try:
                from msdmd.collect import collect, collection_errors
                measured = collect(root, repository, source_commit=revision,
                                   max_file_bytes=max_file_bytes, max_total_bytes=max_total_bytes)
                if measured["source"]["git_head"] != revision or measured["source"]["dirty_worktree"] is not False:
                    raise ValueError("MSDMD source identity differs from the clean cloned commit")
                for item in measured["discovery"]:
                    source = uchc["files"].get(item["file"])
                    if source and item.get("content_sha256") and source["source_sha256"] != item["content_sha256"]:
                        raise ValueError("source digest differs for " + item["file"])
                collection = measured
                # collect() reports missing readers as data, not exceptions.
                errors = collection_errors(measured)
                unavailable = sorted(run["reader_id"] for run in measured["reader_runs"]
                                     if run["status"] == "runtime-unavailable")
                if errors or unavailable:
                    msdmd_status = "partial"
                    codes = sorted({str(item.get("code")) for item in errors})
                    failures.append({"stage": "msdmd", "error_type": "IncompleteCollection",
                                     "reason": f"{len(errors)} error diagnostics ({', '.join(codes) or 'none'}); "
                                               f"runtime-unavailable readers: {', '.join(unavailable) or 'none'}"})
                else:
                    msdmd_status = "complete"
            except Exception as exc:
                msdmd_status = "failed"
                failures.append({"stage": "msdmd", "error_type": type(exc).__name__, "reason": str(exc)})
    dependencies, comparison = compare(graphs, collection, calls)
    comparison["status"] = msdmd_status
    status = "complete"
    if failures:
        status = "partial" if uchc["status"] in {"complete", "partial"} or msdmd_status in {"complete", "partial"} else "failed"
    return {"schema": "skill-lib.repository-audit/2", "checkout": checkout, "status": status,
            "failures": failures, "uchc": uchc, "function_graphs": graphs,
            "dependencies": dependencies, "msdmd": comparison}


def write_audit(url, directory, *, max_file_bytes=2*1024**2, max_total_bytes=256*1024**2):
    """Publish both views of a completed or interrupted measurement."""
    model = _report(url, max_file_bytes, max_total_bytes)
    graphs, dependencies, comparison = model["function_graphs"], model["dependencies"], model["msdmd"]
    model_bytes = json.dumps(model, sort_keys=True, indent=2, ensure_ascii=True).encode() + b"\n"
    human_bytes = render(model).encode("utf-8", errors="backslashreplace")
    digest = sha256(sha256(model_bytes).digest() + sha256(human_bytes).digest()).hexdigest()
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / digest
    if not destination.is_dir():
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            stage = Path(tmp, "report")
            stage.mkdir()
            (stage / "model.json").write_bytes(model_bytes)
            (stage / "human.html").write_bytes(human_bytes)
            try:
                stage.rename(destination)
            except OSError:
                if not destination.is_dir():
                    raise
    return {"id": digest, "checkout": model["checkout"], "functions": len(graphs["functions"]),
            "status": model["status"], "uchc_status": model["uchc"]["status"],
            "msdmd_status": comparison["status"], "failure_count": len(model["failures"]),
            "call_sites": {scope: len(rows) for scope, rows in dependencies.items()},
            "unresolved_source_observations": len(graphs["coverage"]["unresolved"]),
            "msdmd_diagnostics": len(comparison["diagnostics"]),
            "graphs": {name: {"uri": f"skill-lib://repo-audit/{digest}/{name}",
                              "bytes": len(data), "sha256": sha256(data).hexdigest()}
                       for name, data in (("human.html", human_bytes), ("model.json", model_bytes))}}


def graph_file(directory, audit_id, name):
    if not re.fullmatch("[a-f0-9]{64}", audit_id) or name not in ("human.html", "model.json"):
        raise ValueError("unknown repository audit graph")
    path = Path(directory).resolve() / audit_id / name
    if path.resolve() != path or not path.is_file():
        raise ValueError("unknown repository audit graph")
    return path


def read_page(directory, audit_id, name, offset=0, limit=8192):
    """Read a UTF-8 page at a byte cursor returned by the previous call."""
    if offset < 0 or not 4 <= limit <= 65536:
        raise ValueError("expected a nonnegative byte offset and a 4–65536 byte page")
    with graph_file(directory, audit_id, name).open("rb") as src:
        size = os.fstat(src.fileno()).st_size
        if offset > size:
            raise ValueError("offset exceeds artifact size")
        src.seek(offset)
        data = src.read(limit)
    try:
        text = data.decode()
    except UnicodeDecodeError as exc:
        if exc.reason != "unexpected end of data":
            raise ValueError("offset must start at a UTF-8 character") from exc
        data = data[:exc.start]
        text = data.decode()
    cursor = offset + len(data)
    return {"text": text, "next_offset": cursor if cursor < size else None, "bytes": size}
# ratios: loc_comments=136:4 imports_exports=14:3 calls_definitions=59:4
