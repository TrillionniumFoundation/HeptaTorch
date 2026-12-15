#!/usr/bin/env python3
"""Collect all actual triangular out= and in-place writes in the fixed private Torch."""
import ast
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_autograd_v1/reference.py"
ORIGINAL_SHA = "3e2aa8abc51709c0d330e14f7df2b8b2c94f037425f047d020e3bb6aa1260179"
SOURCE_NAMES = (
    "tests/rankn_triangle_write_v1/cases.py", "tests/rankn_triangle_write_v1/reference.py",
    "tests/rankn_triangle_write_v1/reference_rows.py", "tests/rankn_triangle_write_v1/observe.py",
    "tests/rankn_triangle_write_v1/observed_rows.py", "tests/rankn_triangle_write_v1/reference_custody.py",
    "tests/rankn_triangle_autograd_v1/reference.py", "tests/rankn_triangle_autograd_v1/reference_rows.py",
    "tests/triangle_owned_training_v1/reference_custody.py", "tests/rankn_triangle_v1/cases.py",
    "tests/rankn_expand_v1/reference.py", "compatibility/pytorch-oracle-lock.json",
    "compatibility/pytorch-official-wheel-members.json",
)


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("entire original actual collector and fixed environment predicates")
    observation = (HERE / "observe.py").read_bytes()
    parsed = ast.parse(observation)
    if len(parsed.body) != 1 or not isinstance(parsed.body[0], ast.FunctionDef) or parsed.body[0].name != "observe":
        raise ValueError("one complete actual write observation function")
    source_identity = original[original.index(b"def source_identities():"):original.index(b"def tensor_state(")]
    old_observe = original[original.index(b"def observe(torch, row):"):original.index(b"def main():")]
    edits = (
        (source_identity, b'def source_identities():\n    return {name: identity(ROOT / name) for name in WRITE_SOURCE_NAMES}\n\n', 1),
        (old_observe, observation.rstrip() + b"\n\n", 1),
        (b"heptatorch.rankn-triangle-autograd.reference.v1", b"heptatorch.rankn-triangle-write.reference.v1", 1),
        (b"TRIANGLE_AUTOGRAD_REFERENCE", b"TRIANGLE_WRITE_REFERENCE", 2),
    )
    source = original
    for before, after, count in edits:
        if source.count(before) != count or after in source:
            raise ValueError("exact counted actual observation and custody derivation")
        source = source.replace(before, after)
    inverse = source
    for before, after, count in reversed(edits):
        if inverse.count(after) != count:
            raise ValueError("exact complete collector derivation inverse")
        inverse = inverse.replace(after, before)
    if inverse != original or ORIGINAL.read_bytes() != original or (HERE / "observe.py").read_bytes() != observation:
        raise ValueError("entire original collector recovered unchanged and all inputs stable")
    return source


_namespace = dict(__name__="heptatorch_triangle_write_actual_reference", __file__=str(HERE / "reference.py"),
                  WRITE_SOURCE_NAMES=SOURCE_NAMES)
exec(compile(derive(), str(HERE / "derived-reference.py"), "exec"), _namespace)
main = _namespace["main"]

if __name__ == "__main__":
    main()
