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
original = module(ROOT / 'tests/rankn_logical_not_v2/run.py', "logical_not_original_complete_module")
source = function(original.source, "read_reference")
BEFORE = {'bytes': 5519, 'sha256': '05bfe7439fb04992743d11b7c18b096d08a59babf6eeb081d67427eadb6a2f72'}
AFTER = {'bytes': 5540, 'sha256': '0a059b2d17536a57e9e07e3aa52860f974309e442c814616d43b000223395269'}
EDITS = [('report["schema"] == "heptatorch.rankn-logical-not.reference.v1"', 'report["schema"] == "heptatorch.r54.logical-not-smallint.reference.v1"'), ('fixed["schema"] == "heptatorch.rankn-logical-not.input-lock.v1"', 'fixed["schema"] == "heptatorch.r54.logical-not-smallint.input-lock.v1"'), ('{"tests/rankn_logical_not_v2/" + name', '{"tests/r54_logical_not_smallint_v1/" + name'), ('and report["calls"] == fixed["calls"] == 731 and len(samples) == 731', 'and report["calls"] == fixed["calls"] == 244 and len(samples) == 244'), ('and report["success_calls"] == fixed["success_calls"] == 731', 'and report["success_calls"] == fixed["success_calls"] == 244')]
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
cases = module(HERE / "cases.py", "logical_not_additional244_reader_cases")
scope = dict(original.read_reference.__globals__)
scope.update(HERE=HERE, ROOT=ROOT, cases=cases)
exec(compile(source, str(HERE / "derived-reference-readback.py"), "exec"), scope)
read_reference = scope["read_reference"]
