# ratios: loc_comments=122:2 imports_exports=3:1 calls_definitions=52:3
"""Compare independent source observations with a fresh MSDMD collection."""

from collections import defaultdict
from pathlib import PurePosixPath
import posixpath


def _module_names(file):
    path = PurePosixPath(file).with_suffix("")
    if path.name == "__init__":
        path = path.parent
    return ".".join(path.parts)


def _import_candidates(file, value, modules, files):
    module = value["module"]
    if file.endswith((".py", ".pyw")):
        level = value.get("level", 0)
        if level:
            parts = list(PurePosixPath(file).parent.parts)
            if level > len(parts):
                return []
            module = ".".join(filter(None, [*parts[:len(parts)-level+1], module.lstrip(".")]))
        names = [module]
        if value.get("kind") == "from_import":
            names.append(".".join(filter(None, (module, value["name"]))))
        return sorted({path for name in names for path in modules.get(name, ())})
    if not module.startswith(("./", "../")):
        return []
    base = posixpath.normpath(posixpath.join(posixpath.dirname(file), module))
    choices = [base] if PurePosixPath(base).suffix else [
        stem + ext for stem in (base, base + "/index")
        for ext in (".js", ".jsx", ".ts", ".tsx", ".cjs", ".mjs", ".cts", ".mts")]
    return sorted(files.intersection(choices))


def compare(graphs, collection):
    """Compare like evidence at function, module-pair and declared call scope."""
    functions = {fn["id"]: fn for fn in graphs["functions"]}
    files = set(graphs["coverage"]["analyzed"])
    modules = defaultdict(set)
    targets = defaultdict(set)
    declarations = defaultdict(list)
    for file in files:
        if file.endswith((".py", ".pyw")):
            modules[_module_names(file)].add(file)
            if file.startswith("src/") and "src/__init__.py" not in files:
                modules[_module_names(file[4:])].add(file)
    for fn, entry in functions.items():
        file = entry["file"]
        name = fn.removeprefix(file + "::")
        targets[fn].add(fn)
        targets[_module_names(file) + "." + name].add(fn)
        if file.startswith("src/") and "src/__init__.py" not in files:
            targets[_module_names(file[4:]) + "." + name].add(fn)

    calls = {"intrafile": [], "interfile": []}
    by_target = defaultdict(list)
    file_pairs = defaultdict(int)
    for edge in graphs["consumes"]:
        if edge["kind"] not in {"call_target", "call"}:
            continue
        caller, callee = edge["to"], edge["from"]
        file = functions[caller]["file"]
        other = functions[callee]["file"]
        call = {"caller": caller, "callee": callee, "file": file, "line": edge["line"],
                "declarations": []}
        calls["intrafile" if file == other else "interfile"].append(call)
        by_target[file, callee].append(call)
        file_pairs[file, other] += 1

    native_imports = []
    for fact in collection["facts"]:
        file = fact["source"]["file"]
        value = fact["native"]["value"]
        if fact["kind"] in {"callable-declaration", "exported-declaration", "symbol-declaration"}:
            if name := value.get("qualified_name"):
                declarations[f"{file}::{name}"].append(fact["address"])
        if fact["kind"] != "dependency":
            continue
        row = {"file": file, "address": fact["address"], "value": value,
               "scope": fact["subject"], "location": fact["source"]["location"]}
        if isinstance(value, dict) and "module" in value and fact["extraction"]["reader_id"] in {
                "python-ast", "typescript-compiler"}:
            candidates = _import_candidates(file, value, modules, files)
            row["candidate_files"] = candidates
            if len(candidates) == 1:
                count = file_pairs[file, candidates[0]]
                row.update(status="observed_file_pair" if count else "no_observed_call", call_sites=count)
            else:
                row["status"] = "ambiguous" if candidates else "unresolved_target"
        else:
            row["status"] = "different_scope"
        native_imports.append(row)

    imports_by_file = defaultdict(list)
    for item in native_imports:
        if "candidate_files" in item:
            imports_by_file[item["file"]].append(item)

    checked = []
    for decl in collection["declarations"]:
        if decl["block"] != "DEPENDENCIES":
            continue
        file = decl["file"]
        for field in ("calls", "imports", "requires", "provides", "external"):
            for token in decl["fields"].get(field, "").split(","):
                token = token.strip()
                if not token:
                    continue
                row = {"file": file, "field": field, "target": token, "declaration": decl["address"]}
                if field == "calls":
                    matches = targets.get(token, set()) | ({file + "::" + token} & functions.keys())
                    row["candidates"] = sorted(matches)
                    if len(matches) == 1:
                        evidence = by_target[file, next(iter(matches))]
                        row["status"] = "corroborated" if evidence else "declaration_only"
                        for call in evidence:
                            call["declarations"].append(decl["address"])
                    else:
                        row["status"] = "ambiguous" if matches else "unresolved_target"
                elif field == "imports":
                    evidence = [item["address"] for item in imports_by_file.get(file, ())
                                if item["value"].get("module") == token]
                    row.update(status="native_declaration" if evidence else "declaration_only", facts=evidence)
                else:
                    row["status"] = "different_scope"
                checked.append(row)
    return calls, {
        "functions": [{"function": fn, "declarations": declarations.get(fn, [])} for fn in functions],
        "native_dependencies": native_imports, "dependency_declarations": checked,
        "coverage": collection["coverage"], "reader_runs": collection["reader_runs"],
        "discovery": collection["discovery"], "diagnostics": collection["diagnostics"],
        "conflicts": collection["conflicts"], "source": collection["source"],
    }
# ratios: loc_comments=122:2 imports_exports=3:1 calls_definitions=52:3
