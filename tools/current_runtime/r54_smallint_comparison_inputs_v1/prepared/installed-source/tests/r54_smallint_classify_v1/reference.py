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

original = module(HERE.parent / "rankn_typed_classify_v1/reference.py", "smallint_complete_original_reference")
source = original._installation_main
BEFORE = {'bytes': 5900, 'sha256': '0193e3cac9fa34bee82b112a9b747b772a70c74467e7ff838ced1c8e5286ae24'}
AFTER = {'bytes': 5903, 'sha256': 'ddf166ae0fb46b096f5ddd9c70eb7f2c501a283f27823be4bdf1c3fa2eb020f1'}
EDITS = [('fixed["schema"] == "heptatorch.rankn-typed-classify.input-lock.v1"', 'fixed["schema"] == "heptatorch.r54.smallint-classify.input-lock.v1"'), ('and len(rows) == fixed["cases"] == 731', 'and len(rows) == fixed["cases"] == 1068'), ('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2193', 'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 3204'), ('schema="heptatorch.rankn-typed-classify.reference.v1"', 'schema="heptatorch.r54.smallint-classify.reference.v1"')]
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
scope = dict(original.main.__globals__)
scope.update(__name__="smallint_actual_reference", __file__=str(Path(__file__).resolve()), HERE=HERE, ROOT=ROOT)
collect, collect_noad = scope["collect"], scope["collect_noad"]
exec(compile(source, str(HERE / "complete-additive-reference-main.py"), "exec"), scope)
if scope["collect"] is not collect or scope["collect_noad"] is not collect_noad:
    raise ValueError("all actual collector functions retained")
main = scope["main"]
if __name__ == "__main__":
    main()
