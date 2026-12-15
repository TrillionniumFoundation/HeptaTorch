#!/usr/bin/env python3
"""Completely read actual write results, including every diagnostic and error after-state."""
import ast
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_autograd_v1/reference_rows.py"
ORIGINAL_SHA = "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df"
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
        raise ValueError("entire original actual reference reader")
    row_source = (HERE / "observed_rows.py").read_bytes()
    parsed = ast.parse(row_source)
    if len(parsed.body) != 1 or not isinstance(parsed.body[0], ast.FunctionDef) or parsed.body[0].name != "validate_rows":
        raise ValueError("one complete actual write observation reader")
    source_names = original[original.index(b"SOURCES=("):original.index(b"ARTIFACTS=(")]
    begin = b"    counts=dict(success=0,error=0,backward_success=0,backward_error=0)\n"
    end = b'    need(counts==report["counts"],"all actual outcome counts")'
    row_block = original[original.index(begin):original.index(end)]
    edits = (
        (source_names, b"SOURCES=WRITE_SOURCE_NAMES\n", 1),
        (row_block, b"    counts=WRITE_VALIDATE_ROWS(rows,recipes,validate_snapshot,digest,need)\n", 1),
        (b"heptatorch.rankn-triangle-autograd.reference.v1", b"heptatorch.rankn-triangle-write.reference.v1", 1),
        (b"TRIANGLE_AUTOGRAD_REFERENCE", b"TRIANGLE_WRITE_REFERENCE", 2),
    )
    source = original
    for before, after, count in edits:
        if source.count(before) != count or after in source:
            raise ValueError("exact counted actual write reader derivation")
        source = source.replace(before, after)
    inverse = source
    for before, after, count in reversed(edits):
        if inverse.count(after) != count:
            raise ValueError("exact complete write reader inverse")
        inverse = inverse.replace(after, before)
    if inverse != original or ORIGINAL.read_bytes() != original or (HERE / "observed_rows.py").read_bytes() != row_source:
        raise ValueError("entire original provenance predicates recovered unchanged")
    scope = dict(__name__="heptatorch_actual_write_rows", __file__=str(HERE / "observed_rows.py"))
    exec(compile(row_source, str(HERE / "observed_rows.py"), "exec"), scope)
    return source, scope["validate_rows"]


_source, _validate = derive()
_namespace = dict(__name__="heptatorch_triangle_write_reference_reader", __file__=str(HERE / "reference_rows.py"),
                  WRITE_SOURCE_NAMES=SOURCE_NAMES, WRITE_VALIDATE_ROWS=_validate)
exec(compile(_source, str(HERE / "derived-reference-rows.py"), "exec"), _namespace)
for _name in ("read", "main", "canonical", "digest", "identity", "validate_snapshot", "need"):
    globals()[_name] = _namespace[_name]

if __name__ == "__main__":
    main()
