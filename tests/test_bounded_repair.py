"""An MSDMD symbol identity scopes a prescribed single-line fixture repair."""
from msdmd.module_projection import project_python_module


def test_module_scoped_repair_with_same_named_protected_symbol(tmp_path):
    protected = tmp_path / "legacy.py"
    broken = tmp_path / "current.py"
    original = "def step(x):\n    return x - 1\n"
    for path in (protected, broken):
        path.write_text(original)
    protected_bytes = protected.read_bytes()
    target = "python:example/repair:current.py::function:step"
    selected = []
    for path in (protected, broken):
        for row in project_python_module(path, root=tmp_path, repo="example/repair"):
            if row.get("record_type") == "symbol" and row["id"] == target:
                selected.append((path, row["source_span"]))
    (owner, span), = selected
    lines = owner.read_text().splitlines(keepends=True)
    last = span["end"]["line"] - 1
    assert lines[last] == "    return x - 1\n"
    lines[last] = "    return x + 1\n"
    owner.write_text("".join(lines))
    assert protected.read_bytes() == protected_bytes
    for path, expected in [(broken, 4), (protected, 2)]:
        namespace = {}
        exec(path.read_text(), namespace)
        assert namespace["step"](3) == expected
