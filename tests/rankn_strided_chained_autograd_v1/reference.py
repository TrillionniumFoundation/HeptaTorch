#!/usr/bin/env python3
"""Collect all actual direct-leaf strided AD outcomes in the fixed private Torch."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_autograd_v1/reference.py"
ORIGINAL_SHA = "3e2aa8abc51709c0d330e14f7df2b8b2c94f037425f047d020e3bb6aa1260179"
SOURCE_NAMES = ('tests/rankn_strided_chained_autograd_v1/cases.py', 'tests/rankn_strided_chained_autograd_v1/reference.py', 'tests/rankn_strided_chained_autograd_v1/reference_rows.py', 'tests/rankn_strided_chained_autograd_v1/observe.py', 'tests/rankn_strided_chained_autograd_v1/observed_rows.py', 'tests/rankn_triangle_autograd_v1/reference.py', 'tests/rankn_triangle_autograd_v1/reference_rows.py', 'tests/rankn_expand_v1/reference.py', 'compatibility/pytorch-oracle-lock.json', 'compatibility/pytorch-official-wheel-members.json', 'tests/rankn_strided_autograd_v1/observed_rows.py', 'tests/rankn_strided_chained_autograd_v1/reference-derivation.json')


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("entire original actual collector and fixed environment predicates")
    observation = (HERE / "observe.py").read_bytes()
    parsed = ast.parse(observation)
    if len(parsed.body) != 1 or not isinstance(parsed.body[0], ast.FunctionDef) or parsed.body[0].name != "observe":
        raise ValueError("one complete actual strided AD observation function")
    source_identity = original[original.index(b"def source_identities():"):original.index(b"def tensor_state(")]
    old_observe = original[original.index(b"def observe(torch, row):"):original.index(b"def main():")]
    edits = (
        (source_identity, b'def source_identities():\n    return {name: identity(ROOT / name) for name in STRIDED_AD_SOURCE_NAMES}\n\n', 1),
        (old_observe, observation.rstrip() + b"\n\n", 1),
        (b"heptatorch.rankn-triangle-autograd.reference.v1", b"heptatorch.rankn-strided-chained-autograd.reference.v1", 1),
        (b"TRIANGLE_AUTOGRAD_REFERENCE", b"STRIDED_CHAINED_AUTOGRAD_REFERENCE", 2),
        (b"fixtures.coverage(rows)", b"STRIDED_AD_COVERAGE(rows)", 2),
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


def coverage(rows):
    raw = json.dumps(rows, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if len(rows) != 1032 or hashlib.sha256(raw).hexdigest() != "6c91b6643fadc12adbddef41cf4d6b24b890d66f177bfa82b3e721dab603d729":
        raise ValueError("entire independently fixed chained1032 population")
    return dict(cases=len(rows), backward_calls=sum(len(r["seeds"]) for r in rows),
        view_constructions=sum(len(r["views"]) for r in rows),
        chain_depths=sorted({r["chain_depth"] for r in rows}),
        leaf_ranks=sorted({len(r["leaf"]["shape"]) for r in rows}),
        view_ranks=sorted({len(g["shape"]) for r in rows for g in r["views"]}),
        families={f:sum(r["family"] == f for r in rows) for f in sorted({r["family"] for r in rows})},
        contiguous_intermediate_inputs=True, intermediate_grad_retention=False,
        numerical_expected_values_computed=False, actual_torch_executed=False)


_namespace = dict(__name__="heptatorch_strided_autograd_actual_reference", __file__=str(HERE / "reference.py"),
                  STRIDED_AD_SOURCE_NAMES=SOURCE_NAMES, STRIDED_AD_COVERAGE=coverage)
exec(compile(derive(), str(HERE / "derived-reference.py"), "exec"), _namespace)
main = _namespace["main"]

if __name__ == "__main__":
    main()
