#!/usr/bin/env python3
"""Cold-build the exact F32 triangle autograd successor twice from qualified2305."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_v1/build.py"
ORIGINAL_SHA = "dc5dbcd689bbae2aba53cd5c15079a3f93f30ed3d62ee291b7c4c7b896577ee9"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def derive():
    original = ORIGINAL.read_bytes()
    need(hashlib.sha256(original).hexdigest() == ORIGINAL_SHA, "exact complete frozen paired builder")
    specification = (HERE / "build-edits.json").read_bytes()
    spec = json.loads(specification)
    need(spec["original_sha256"] == ORIGINAL_SHA, "exact derivation parent")
    result = original
    for edit in spec["edits"]:
        old, new = edit["before"].encode(), edit["after"].encode()
        need(old and new and result.count(old) == 1 and new not in result, "unique complete edit " + edit["name"])
        result = result.replace(old, new, 1)
    inverse = result
    for edit in reversed(spec["edits"]):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(new) == 1, "unique complete inverse " + edit["name"])
        inverse = inverse.replace(new, old, 1)
    need(inverse == original, "whole original builder inverse")
    def segments(raw):
        text = raw.decode()
        return {node.name: ast.get_source_segment(text, node) for node in ast.walk(ast.parse(text))
                if isinstance(node, ast.FunctionDef)}
    before, after = segments(original), segments(result)
    helpers = ("need", "read", "identity", "dump", "inventory", "save", "bind", "child", "run")
    need(all(before[name] == after[name] for name in helpers), "complete native process and hash helpers unchanged")
    first, last = b"        builds = {}\n", b"        report.update(status="
    need(original.split(first, 1)[1].split(last, 1)[0] ==
         result.split(first, 1)[1].split(last, 1)[0], "complete paired compile and final product rechecks unchanged")
    need(ORIGINAL.read_bytes() == original and (HERE / "build-edits.json").read_bytes() == specification,
         "derivation inputs stable")
    return result, {"original_sha256": ORIGINAL_SHA, "derived_sha256": hashlib.sha256(result).hexdigest(),
                    "edits_sha256": hashlib.sha256(specification).hexdigest(), "complete_original_inverse": True,
                    "native_sequence_unchanged": True, "complete_helpers_unchanged": list(helpers)}


if __name__ == "__main__":
    source, derivation = derive()
    namespace = {"__name__": "__main__", "__file__": str(HERE / "build.py"),
                 "TRIANGLE_AUTOGRAD_DERIVATION": derivation}
    exec(compile(source, str(HERE / "derived-build.py"), "exec"), namespace)
