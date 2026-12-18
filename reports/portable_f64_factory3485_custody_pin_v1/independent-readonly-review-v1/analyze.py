"""Independent syntax and literal-only review; never import or invoke reviewed readers."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

FIXED = {
    "derive.py": (5658, "c600297188cc769274b724cb26167120cc4847993fdbcf041c864a2c08739707"),
    "basis-custody.py": (10024, "de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45"),
    "inputs.json": (533, "14c30fb253766356d28cc9c60b21ac880d0088f1d092c61ed9323834218049a8"),
    "basis-binding.py": (25830, "0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a"),
    "isolation.py": (48511, "1aa84edc7113695ecada55f56e7d2a8c49f1eb87af0bf452b5e79d6b002886f6"),
}
CANDIDATE = (10090, "1e6e5011ad94bb2df986ecf8f7dfe27ced397c303d35d31a3b2c4a595b680803")

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())

def definitions(raw):
    lines = raw.splitlines(keepends=True)
    nodes = [node for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
    need(len(nodes) == len({node.name for node in nodes}), "unique top-level function names")
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno]) for node in nodes}

def direct_calls(name, raw):
    tree = ast.parse(raw)
    result = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = node.func
        is_read = (name == "basis-custody.py" and isinstance(fn, ast.Name) and fn.id == "read")
        is_read = is_read or (isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name)
                             and fn.value.id == "K" and fn.attr == "read")
        if not is_read:
            continue
        expected = node.args[1] if len(node.args) > 1 else next(
            (item.value for item in node.keywords if item.arg == "expected"), None)
        result.append(dict(line=node.lineno, expression=ast.unparse(node),
                           supplied_expected=None if expected is None else ast.unparse(expected)))
    return sorted(result, key=lambda row: row["line"])

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(args.sources.is_absolute() and args.sources.resolve(strict=True) == args.sources,
         "canonical fixed source-copy directory")
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True) == args.output.parent
         and not args.output.exists() and not args.output.is_symlink(), "fresh independent report")
    payload = {name: (args.sources / name).read_bytes() for name in FIXED}
    for name, raw in payload.items():
        need((len(raw), hashlib.sha256(raw).hexdigest()) == FIXED[name], "complete fixed source " + name)
    lock = json.loads(payload["inputs.json"])
    need(set(lock["files"]) == {"basis-custody.py", "derive.py"}, "complete original two-file lock")
    for name, row in lock["files"].items():
        need(row == dict(bytes=FIXED[name][0], sha256=FIXED[name][1], mode="100644"),
             "exact original lock entry")
    tree = ast.parse(payload["derive.py"])
    assignments = [node for node in tree.body if isinstance(node, ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == "EDITS"]
    need(len(assignments) == 1, "one literal edit declaration")
    edits = ast.literal_eval(assignments[0].value)
    need(type(edits) is tuple and len(edits) == 3 and all(
        type(item) is tuple and len(item) == 2 and all(type(part) is bytes for part in item)
        for item in edits), "exact three byte-literal edits; no reviewed code executed")
    original = payload["basis-custody.py"]
    candidate = original
    spans = []
    for before, after in edits:
        need(candidate.count(before) == 1, "unique edit occurrence")
        offset = candidate.index(before)
        spans.append(dict(offset=offset, before=before.decode(), after=after.decode()))
        candidate = candidate[:offset] + after + candidate[offset + len(before):]
    need((len(candidate), hashlib.sha256(candidate).hexdigest()) == CANDIDATE,
         "entire independently reconstructed candidate")
    reverse = candidate
    for row in reversed(spans):
        offset, old, new = row["offset"], row["before"].encode(), row["after"].encode()
        need(reverse[offset:offset + len(new)] == new, "complete inverse span")
        reverse = reverse[:offset] + old + reverse[offset + len(new):]
    need(reverse == original, "full literal inverse equals exact original")
    old_defs, new_defs = definitions(original), definitions(candidate)
    need(list(old_defs) == list(new_defs), "all original function names and order")
    changed = [name for name in old_defs if old_defs[name] != new_defs[name]]
    need(changed == ["read"], "only complete read definition changes")
    callsites = {name: direct_calls(name, payload[name]) for name in
                 ("basis-custody.py", "basis-binding.py", "isolation.py")}
    assignments_to_reviewed_helpers = []
    for name in ("basis-binding.py", "isolation.py"):
        for node in ast.walk(ast.parse(payload[name])):
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del)):
                if isinstance(node.value, ast.Name) and node.value.id == "K" and node.attr in {"read", "pin", "same"}:
                    assignments_to_reviewed_helpers.append(dict(file=name, line=node.lineno, attribute=node.attr))
    need(not assignments_to_reviewed_helpers, "no direct reassignment of K.read, K.pin or K.same in reviewed callers")
    need(all((args.sources / name).read_bytes() == raw for name, raw in payload.items()),
         "all reviewed source-copy bytes remain unchanged")
    report = dict(
        schema="heptatorch.noalias3485.custody-pin-independent-static-review.v1",
        status="PASS_FINITE_FIXED_SOURCE_SYNTAX_AND_WHOLE_LITERAL_INVERSE_ONLY",
        sources={name: pin(raw) for name, raw in payload.items()},
        complete_candidate=pin(candidate), complete_inverse=pin(reverse),
        literal_edits=spans, changed_functions=changed,
        ordered_function_names=list(old_defs),
        unchanged_complete_functions={name: pin(raw) for name, raw in old_defs.items() if name != "read"},
        reviewed_direct_read_calls=callsites,
        direct_helper_reassignments=assignments_to_reviewed_helpers,
        reviewed_modules_imported=False, derived_module_executed=False,
        full_reader_executed=False, finite_behavior_controls_rerun=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        performance_qualified=False, pair_qualified=False, runtime_qualified=False,
        scope="AST and complete-byte checks only; the accompanying review states the fixed-function and ordinary-JSON normal-return boundary.")
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    args.output.chmod(0o644)
    need(args.output.read_bytes() == raw, "complete static report readback")
    print(json.dumps(dict(status=report["status"], report=pin(raw)), sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
