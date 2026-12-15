#!/usr/bin/env python3
"""Reconstruct common2305 and cold-build the combined triangle image twice."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_indices_v1/build.py"
ORIGINAL_SHA = "549508e11f4fc523a0ff6dfd2ff15f4eda682d646f5967ed1928e1b45f944e37"


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("exact complete original paired index builder")
    specification = (HERE / "build-edits.json").read_bytes()
    spec = json.loads(specification)
    if spec["original_sha256"] != ORIGINAL_SHA:
        raise ValueError("exact build derivation parent")
    source = original
    for edit in spec["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        if not before or not after or source.count(before) != 1 or after in source:
            raise ValueError("unique entire derivation edit: " + edit["name"])
        source = source.replace(before, after, 1)
    inverse = source
    for edit in reversed(spec["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        if inverse.count(after) != 1:
            raise ValueError("unique complete derivation inverse")
        inverse = inverse.replace(after, before, 1)
    if inverse != original:
        raise ValueError("whole original paired builder inverse")
    def functions(raw):
        text = raw.decode()
        return {node.name: ast.get_source_segment(text, node) for node in ast.walk(ast.parse(text))
                if isinstance(node, ast.FunctionDef)}
    before, after = functions(original), functions(source)
    helpers = ("need", "read", "identity", "dump", "inventory", "save", "bind", "child", "run")
    if any(before[name] != after[name] for name in helpers):
        raise ValueError("whole process, binding and product helpers unchanged")
    start, end = b"        builds = {}\n", b"        report.update(status="
    if original.split(start, 1)[1].split(end, 1)[0] != source.split(start, 1)[1].split(end, 1)[0]:
        raise ValueError("whole paired build and final product recheck sequence unchanged")
    if ORIGINAL.read_bytes() != original or (HERE / "build-edits.json").read_bytes() != specification:
        raise ValueError("all derivation inputs remain stable")
    return source, {"original_sha256": ORIGINAL_SHA,
                    "derived_sha256": hashlib.sha256(source).hexdigest(),
                    "edits_sha256": hashlib.sha256(specification).hexdigest(),
                    "complete_original_inverse": True, "native_sequence_unchanged": True,
                    "complete_helpers_unchanged": list(helpers)}


_source, _derivation = derive()
_namespace = {"__name__": "heptatorch_triangle_integrated_derived_build",
              "__file__": str(HERE / "build.py"),
              "TRIANGLE_INTEGRATED_DERIVATION": _derivation,
              "TRIANGLE_INTEGRATED_ORIGINAL": str(ORIGINAL),
              "TRIANGLE_INTEGRATED_ORIGINAL_SHA": ORIGINAL_SHA}
exec(compile(_source, str(HERE / "derived-build.py"), "exec"), _namespace)
for _name in ("need", "read", "identity", "dump", "inventory", "TOOLS", "main"):
    globals()[_name] = _namespace[_name]

if __name__ == "__main__":
    main()
