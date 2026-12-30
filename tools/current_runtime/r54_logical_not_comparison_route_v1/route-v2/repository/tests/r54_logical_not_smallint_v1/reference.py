"""Complete fixed original function, with explicit full reversible specialization."""
import ast
import hashlib
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value
def function(source, name):
    lines = source.splitlines(keepends=True)
    nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(nodes) != 1:
        raise ValueError("one complete original function")
    n = nodes[0]
    return "".join(lines[n.lineno - 1:n.end_lineno])
original = module(ROOT / 'tests/rankn_logical_not_v2/reference.py', "logical_not_original_complete_module")
source = original._installation_main
BEFORE = {'bytes': 5998, 'sha256': '7eb60f973af50ac3a9138327a9a7b74a880062f14175009a51408cac9f6ac67a'}
AFTER = {'bytes': 6012, 'sha256': 'a7107a3c8a853af9638d3fbd031568006029dea20e1f0f11205974800beeac70'}
EDITS = [('fixed["schema"] == "heptatorch.rankn-logical-not.input-lock.v1"', 'fixed["schema"] == "heptatorch.r54.logical-not-smallint.input-lock.v1"'), ('and len(rows) == fixed["cases"] == 731', 'and len(rows) == fixed["cases"] == 244'), ('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 731', 'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 244'), ('schema="heptatorch.rankn-logical-not.reference.v1"', 'schema="heptatorch.r54.logical-not-smallint.reference.v1"')]
if len(source.encode()) != BEFORE["bytes"] or hashlib.sha256(source.encode()).hexdigest() != BEFORE["sha256"]:
    raise ValueError("whole exact original body")
initial = source
for old, new in EDITS:
    if source.count(old) != 1:
        raise ValueError("exact full-body specialization")
    source = source.replace(old, new)
inverse = source
for old, new in reversed(EDITS):
    if inverse.count(new) != 1:
        raise ValueError("exact complete inverse site")
    inverse = inverse.replace(new, old)
if inverse != initial or len(source.encode()) != AFTER["bytes"] or hashlib.sha256(source.encode()).hexdigest() != AFTER["sha256"]:
    raise ValueError("every byte of original restores")
DERIVATION = dict(whole_before=BEFORE, whole_after=AFTER, edits=EDITS, complete_original_inverse=True)
scope = dict(original.main.__globals__)
scope.update(HERE=HERE, ROOT=ROOT, __name__="logical_not_additional244_reference")
collect, collect_noad = scope["collect"], scope["collect_noad"]
exec(compile(source, str(HERE / "derived-reference-main.py"), "exec"), scope)
if scope["collect"] is not collect or scope["collect_noad"] is not collect_noad:
    raise ValueError("all original actual collector functions retained")
main = scope["main"]
if __name__ == "__main__":
    main()
