# ratios: loc_comments=123:2 imports_exports=3:1 calls_definitions=60:5
"""Render the source graph and declaration evidence as navigable offline HTML."""

from collections import Counter, defaultdict
from hashlib import sha256
from html import escape


def _anchor(name):
    return sha256(name.encode("utf-8", "surrogatepass")).hexdigest()


def _list(rows):
    return "<ul>" + "".join("<li>" + row + "</li>" for row in rows) + "</ul>"


def _call_diagram(caller, neighbors):
    """Draw the distinct direct call targets for one function; labels link to their source node."""
    if not neighbors:
        return ""
    height = 48 * len(neighbors)
    middle = height / 2
    svg = [f'<svg viewBox="0 0 660 {height}" width="660" height="{height}" role="img" '
           f'aria-label="Direct calls from {escape(caller)}"><title>Direct calls from {escape(caller)}</title>',
           f'<text x="4" y="{middle}" dominant-baseline="middle">Caller</text>']
    for index, target in enumerate(neighbors):
        y = 24 + 48 * index
        label = escape(target if len(target) <= 68 else "…" + target[-67:])
        svg.append(f'<path d="M 58 {middle} C 91 {middle}, 91 {y}, 125 {y}" fill="none" '
                   f'stroke="#39715d"/><path d="M 120 {y-4} l 7 4 -7 4" fill="#39715d"/>'
                   f'<a href="#{_anchor(target)}"><title>{escape(target)}</title>'
                   f'<text x="136" y="{y}" dominant-baseline="middle">{label}</text></a>')
    return '<div class="diagram">' + "".join(svg) + '</svg></div>'


def render(model):
    graph = model["function_graphs"]
    check = model["msdmd"]
    checkout = model["checkout"]
    e = escape
    sections = [
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
        'content="width=device-width,initial-scale=1"><title>Repository dependency graph</title>'
        '<style>body{font:1rem/1.55 system-ui;margin:auto;max-width:74rem;padding:1rem;color:#17263a}'
        'summary{cursor:pointer;font-weight:bold}details{padding:.4rem 0 .4rem .7rem}'
        'code,a{overflow-wrap:anywhere}small{color:#405165}ul{padding-left:1.25rem}'
        'a{color:#074f89}.diagram{overflow:auto}svg{font:13px system-ui}svg a{fill:#074f89}section{border-top:1px solid #bbb}</style><main>',
        '<h1>Repository dependency graph</h1>',
        f'<p>{e(checkout["url"])}<br><code>{e(checkout["commit"] or "commit unavailable")}</code></p>',
        '<p>Arrows show direction. Expand a function to see its callers, inputs and outputs. '
        'Line numbers identify static source observations.</p>',
    ]
    uchc = model["uchc"]
    replayed = sum(row["status"] == "source_replayed" for row in uchc["files"].values())
    sections.append(f'<p>Audit <strong>{e(model["status"])}</strong> · UCHC {e(uchc["status"])} · '
                    f'MSDMD {e(check["status"])}</p>')
    if model["failures"]:
        sections.append('<h2>Failed stages</h2>')
        for failure in model["failures"]:
            location = " · ".join(str(failure[key]) for key in ("file", "line", "caller", "callee", "site")
                                  if key in failure)
            sections.append(f'<p><b>{e(failure["stage"])}</b> · {e(location)} · '
                            f'{e(failure["error_type"])} · {e(failure["reason"])}</p>')
    sections.append(f'<p>UCHC {e(uchc["version"] or "unavailable")} replayed {replayed} source files. '
                    'Each resolved call carries an ordered-tree receipt.</p>')
    by_file = defaultdict(list)
    fn_file = {}
    for fn in graph["functions"]:
        by_file[fn["file"]].append(fn)
        fn_file[fn["id"]] = fn["file"]

    def link(name):
        label = e(name)
        return f'<a href="#{_anchor(name)}">{label}</a>' if name in fn_file else label

    call_rows = defaultdict(list)
    neighbors = defaultdict(dict)
    file_counts = Counter()
    for scope, calls in model["dependencies"].items():
        for call in calls:
            caller, callee = call["caller"], call["callee"]
            neighbors[caller][callee] = None
            if scope == "interfile":
                file_counts[call["file"], fn_file[callee]] += 1
            tag = "declared and observed" if call["declarations"] else "source observation"
            call_rows[caller].append(f'calls → {link(callee)} · L{call["line"]} · {scope} · {tag} · <code>{e(call["uchc_root"])}</code>')
            call_rows[callee].append(f'called by ← {link(caller)} · {e(call["file"])} L{call["line"]}')
    sections.append('<h2>Calls between files</h2>')
    if file_counts:
        sections.append(_list(f'{e(a)} → {e(b)} · {n} call site(s)' for (a, b), n in sorted(file_counts.items())))
    else:
        sections.append('<p>Zero resolved cross-file calls.</p>')
    ports = defaultdict(list)
    for side, owner, endpoint, arrow in (("consumes", "to", "from", "←"), ("emits", "from", "to", "→")):
        for edge in graph[side]:
            if edge["kind"] in {"call", "call_target"}:
                continue
            expr = " · " + e(edge["expression"]) if edge.get("expression") else ""
            if "value" in edge:
                expr += f' · evaluated value {edge["value"]}'
            ports[edge[owner]].append(f'{side} {arrow} {link(edge[endpoint])} · {e(edge["kind"])} · {e(edge["scope"])} · L{edge["line"]}{expr}')
    native_symbols = {row["function"]: row["declarations"] for row in check["functions"]}
    sections.append('<h2>Functions</h2>')
    for file, functions in sorted(by_file.items()):
        sections.append(f'<section><h3>{e(file)}</h3>')
        evidence = uchc["files"].get(file, {})
        profile = evidence.get("binding_profile") or evidence.get("profile")
        if profile:
            sections.append(f'<p>UCHC · {e(profile)}</p>')
        for fn in functions:
            name = fn["id"]
            label = e(name.removeprefix(file + "::"))
            sections.append(f'<details id="{_anchor(name)}"><summary>{label} · L{fn["line"]}</summary>')
            if native_symbols[name]:
                sections.append('<small>MSDMD declaration recorded</small>')
            sections.append(_call_diagram(name, neighbors[name]))
            sections.append(_list(call_rows[name] + ports[name]) + '</details>')
        sections.append('</section>')
    sections.append('<h2>MSDMD cross-check</h2>')
    for row in check["dependency_declarations"]:
        sections.append(f'<p>{e(row["file"])} · {e(row["field"])} → {e(row["target"])} · {e(row["status"])}</p>')
    if check["unmatched_functions"]:
        sections.append('<details><summary>MSDMD symbols without a source graph match</summary>')
        sections.append(_list(e(name) for name in check["unmatched_functions"]) + '</details>')
    sections.append('<details><summary>Native dependency declarations</summary>')
    sections.append(_list(f'{e(row["file"])} · {e(str(row["value"]))} · {e(row["status"])}'
                          for row in check["native_dependencies"]) + '</details>')
    gaps = graph["coverage"]["unresolved"]
    sections.append(f'<h2>Coverage</h2><p>{len(graph["coverage"]["analyzed"])} files read for function bodies. '
                    f'{len(gaps)} unresolved source observations. MSDMD covered '
                    f'{check["coverage"].get("denominator", {}).get("count", "unknown")} discovered files.</p>')
    sections.append('<details><summary>Unresolved observations and MSDMD diagnostics</summary>')
    sections.append(_list([f'{e(g["file"])} · {e(g["reason"])}' for g in gaps] +
                          [f'{e(d["source"].get("file") or d["source"].get("address", "unlocated"))} · {e(d["code"])}'
                           for d in check["diagnostics"]]))
    sections.append('</details></main></html>')
    return "\n".join(sections)
# ratios: loc_comments=123:2 imports_exports=3:1 calls_definitions=60:5
