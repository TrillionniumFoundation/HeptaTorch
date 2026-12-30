"""Complete original function with explicit additive binding/count edits."""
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

def function(raw, name):
    lines = raw.splitlines(keepends=True)
    node = next(node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef) and node.name == name)
    return "".join(lines[node.lineno - 1:node.end_lineno])

original = module(HERE.parent / "rankn_typed_classify_v1/run.py", "smallint_complete_original_run")
source = function(original.scope["source"], "read_reference")
BEFORE = {'bytes': 5760, 'sha256': 'bb3d41c50c658fd0beb09bd8cafa6f83186f5af0c8c2ed582d59f1b5b5a0cf49'}
AFTER = {'bytes': 5764, 'sha256': '8e61852abf6abff4fee839d52e4c2deaf115932edd83cf6b5a2155f4a92ec3d9'}
EDITS = [('report["schema"] == "heptatorch.rankn-typed-classify.reference.v1"', 'report["schema"] == "heptatorch.r54.smallint-classify.reference.v1"'), ('fixed["schema"] == "heptatorch.rankn-typed-classify.input-lock.v1"', 'fixed["schema"] == "heptatorch.r54.smallint-classify.input-lock.v1"'), ('{"tests/rankn_typed_classify_v1/" + name', '{"tests/r54_smallint_classify_v1/" + name'), ('and report["calls"] == fixed["calls"] == 2193 and len(samples) == 731', 'and report["calls"] == fixed["calls"] == 3204 and len(samples) == 1068'), ('and report["success_calls"] == fixed["success_calls"] == 2193', 'and report["success_calls"] == fixed["success_calls"] == 3204')]
if len(source.encode()) != BEFORE["bytes"] or hashlib.sha256(source.encode()).hexdigest() != BEFORE["sha256"]:
    raise ValueError("complete original source identity")
initial = source
for before, after in EDITS:
    if source.count(before) != 1:
        raise ValueError("unique complete original adaptation")
    source = source.replace(before, after)
inverse = source
for before, after in reversed(EDITS):
    if inverse.count(after) != 1:
        raise ValueError("unique whole inverse site")
    inverse = inverse.replace(after, before)
if inverse != initial or len(source.encode()) != AFTER["bytes"] or hashlib.sha256(source.encode()).hexdigest() != AFTER["sha256"]:
    raise ValueError("complete original inverse and current complete body")
DERIVATION = dict(whole_before=BEFORE, whole_after=AFTER, edits=EDITS, complete_original_inverse=True)
runtime = module(HERE / "runtime_support.py", "smallint_reference_readback_support")
repository, strict, complete_cases, scopes, manifest = runtime.load()
cases = module(HERE / "cases.py", "smallint_only_added_cases")
scope = dict(original.read_reference.__globals__)
scope.update(HERE=HERE, ROOT=ROOT, cases=cases, s=scopes.support)
exec(compile(source, str(HERE / "complete-additive-reference-readback.py"), "exec"), scope)
read_reference = scope["read_reference"]
