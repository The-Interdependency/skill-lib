# ratios: loc_comments=80:3 imports_exports=13:3 calls_definitions=40:3
"""Produce human and model views of the same commit-bound repository audit."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit

from .audit_comparison import compare
from .audit_render import render


def write_audit(url, directory, *, max_file_bytes=2*1024**2, max_total_bytes=256*1024**2):
    """Acquire once, observe bodies, compare independent declarations, then publish both views."""
    try:
        from pubskill_lib.checkout import public_checkout
        from pubskill_lib.function_graphs import collect_graphs, scope_flow_edges
        from msdmd.collect import collect
    except ImportError as exc:
        raise ValueError("repository auditing requires Python 3.11+ and the companion pubskill-lib checkout") from exc
    with public_checkout(url) as (root, revision):
        parsed = urlsplit(url)
        repository = parsed.netloc.lower() + parsed.path.rstrip("/").removesuffix(".git")
        generated = repository.rsplit("/", 1)[-1] + "_msdmd.ts"
        graphs = collect_graphs(root, max_file_bytes, max_total_bytes, exclude_files={generated})
        graphs["coverage"]["excluded_generated_outputs"] = [generated] if (root / generated).is_file() else []
        scope_flow_edges(graphs)
        collection = collect(root, repository, source_commit=revision,
                             max_file_bytes=max_file_bytes, max_total_bytes=max_total_bytes)
        if collection["source"]["git_head"] != revision or collection["source"]["dirty_worktree"] is not False:
            raise ValueError("could not bind both readers to a clean cloned commit")
        dependencies, comparison = compare(graphs, collection)
        model = {"schema": "skill-lib.repository-audit/1", "checkout": {"url": url, "commit": revision},
                 "function_graphs": graphs, "dependencies": dependencies, "msdmd": comparison}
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
# ratios: loc_comments=80:3 imports_exports=13:3 calls_definitions=40:3
