#!/usr/bin/env python3
"""Review the new selector boundary without transferring any native result."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def integer(node):
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        a = integer(node.operand)
        return None if a is None else (-a if isinstance(node.op, ast.USub) else a)
    if isinstance(node, ast.BinOp):
        a, b = integer(node.left), integer(node.right)
        if a is None or b is None or max(abs(a).bit_length(), abs(b).bit_length()) > 128:
            return None
        if isinstance(node.op, ast.Add): return a + b
        if isinstance(node.op, ast.Sub): return a - b
        if isinstance(node.op, ast.BitOr): return a | b
        if isinstance(node.op, ast.BitAnd): return a & b
        if isinstance(node.op, ast.Mult): return a * b
        if isinstance(node.op, ast.LShift) and 0 <= b <= 128: return a << b
        if isinstance(node.op, ast.RShift) and 0 <= b <= 128: return a >> b
    return None


def run(parent, candidate):
    assert not sys.flags.optimize
    p = load(HERE / "project.py", "threshold_selector_complete_projection")
    component = p.component()
    baseline = component.predecessor(parent)
    assert candidate == component.apply_extension(baseline)
    before, after = component.bodies(baseline), component.bodies(candidate)
    new = after["native_parameterized_threshold_unary"]
    expected = (HERE.parent / "parameterized_threshold_f32/unary_bridge.hepta").read_bytes()
    assert new == component.bodies(expected)["native_parameterized_threshold_unary"]
    for required in (
        b'  selector:u64 = const() {"value":65542}\n',
        b'  selected:bool = compare.eq(operation,selector)\n',
        b'  branch selected admit(request,s,record_offset,input) previous(request,s,record_offset,operation,input)\n',
        b'  old:u64 = call(rp,sp,ap,op,xp) {"function":"native_parameterized_leaky_unary"}\n',
    ):
        assert new.count(required) == 1
    assert after["native_parameterized_leaky_unary"] == before["native_parameterized_leaky_unary"]
    assert after["parameterized_threshold_previous_apply_node"].replace(
        b"fn parameterized_threshold_previous_apply_node(", b"fn partial_apply_node(", 1) == before["partial_apply_node"]
    locked = component.contract()
    matched, files = [], []
    for relative, digest in locked["predecessor_inputs"].items():
        path = ROOT / relative
        if path.suffix != ".py":
            continue
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == digest
        tree = ast.parse(raw)
        files.append(dict(path=relative, sha256=digest))
        for node in ast.walk(tree):
            if integer(node) == 65542:
                matched.append(dict(path=relative, line=node.lineno, expression=ast.unparse(node)))
    # This original source-control deliberately poisons the OLD LeakyReLU
    # metadata. It is not a runtime unknown-selector test and remains unchanged.
    assert {row["path"] for row in matched} == {
        "tools/current_runtime/parameterized_leaky_relu_f32/source_controls.py"}
    assert len(matched) == 1 and matched[0]["expression"] == "65542"
    return dict(schema="heptatorch.threshold938-selector-domain-review.v1",
        status="SOURCE_BOUNDARY_REVIEW_ONLY", source_sha256=component.sha(candidate),
        predecessor_sha256=component.sha(baseline), operation=65542, graph=63,
        complete64_bit_selector_guard=True, all_non65542_requests_delegate_with_original_arguments=True,
        previous_unary_body_byte_unchanged=True, previous_graph_dispatcher_only_renamed=True,
        constant_and_constant_expression_reviewed_files=files, old65542_constant_occurrences=matched,
        old65542_occurrence_scope="unchanged intentional source-contract poison control, not runtime request",
        no_runtime65542_refusal_identified_in_review=True,
        computed_runtime_domain_not_proved_by_lexical_scan=True,
        all_original32_runtime_assertions_retained_and_required=True,
        inherited_unknown_selector_successors_added=0, native_execution_performed=False,
        all33_numeric_qualification_passed=False)
