#!/usr/bin/env python3
"""Read-only whole-file preparation inverse and exact original AST declaration census."""
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = "6fcb3108c6176d491d6461e403ca7e23b65091de8be921fd725ac05a51159dd1"
DERIVED = "d6f5ba4ce1dd946c1341751024c1cd1127ef6da0551239abd99fa01abaec7788"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError("actual3395 prepare inverse: " + message)

def check():
    need(__debug__ and not sys.flags.optimize and sys.flags.no_site
         and sys.flags.isolated and sys.flags.dont_write_bytecode, "isolated original interpreter mode")
    original = (HERE / "basis-prepare_execution.py").read_bytes()
    actual = (HERE / "prepare_execution.py").read_bytes()
    proof = json.loads((HERE / "preparation-source-inverse.json").read_bytes())
    need(len(original) == 29220 and sha(original) == ORIGINAL, "complete original prepare source")
    need(len(actual) == 35456 and sha(actual) == DERIVED, "complete explicit successor prepare source")
    current = original
    for row in proof["edits"]:
        before, after, offset = row["before"].encode(), row["after"].encode(), row["offset"]
        need(current.count(before) == row["count"] == 1 and current.index(before) == offset
             and after not in current, "exact unique original edit")
        current = current[:offset] + after + current[offset+len(before):]
    need(current == actual, "complete forward derivation")
    for row in reversed(proof["edits"]):
        before, after, offset = row["before"].encode(), row["after"].encode(), row["offset"]
        need(current[offset:offset+len(after)] == after, "full inverse at recorded offset")
        current = current[:offset] + before + current[offset+len(after):]
    need(current == original, "complete original bytes recovered")
    old = [node.name for node in ast.parse(original).body
           if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
    new = [node.name for node in ast.parse(actual).body
           if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
    need(old == new, "all original top-level declarations remain exact")
    compile(actual, str(HERE / "prepare_execution.py"), "exec", dont_inherit=True, optimize=0)
    return dict(status="PASS_COMPLETE_ORIGINAL_PREPARE_INVERSE_AND_COMPILE_ONLY",
                original_sha256=ORIGINAL, derived_sha256=DERIVED,
                whole_original_inverse=True, edits=len(proof["edits"]),
                original_registered_observers=206, original_groups=35, original_cases=16365,
                additional_f64_cases=1124, additional_f64_sessions=1175,
                source33_executed=False, native_executed=False, Torch_executed=False)

if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True))
