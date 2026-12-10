#!/usr/bin/env python3
"""Retain the complete Threshold9680 tail gate and its second build receipt.

The Shrinks integration wraps native_parameterized_threshold_unary and retains
its complete old definition as shrink_previous_parameterized_unary. This bridge
admits that exact wrapper/alias pair. A separate source derivative gives the
second cold-build receipt its own binding, preserving the final full receipt
comparison after the composed-activation selector loop.
"""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ORIGINAL = RUNTIME / "empty_saved_view_lifetime/validation/threshold_successor_v2.py"
ORIGINAL_SHA256 = "2aa17b74d05c9f829b71dd1e629ff962b5b5592cd5834a113484eb654b91f619"
FUNCTION = "native_parameterized_threshold_unary"
ALIAS = "shrink_previous_parameterized_unary"
ROUTE = RUNTIME / "shrink_activations_f32/unary.hepta"
ROUTE_SHA256 = "d0b3000bdfd2bf744be093559e5af5b7e23c1cb177f8ce96f788504cbe832f63"
BEFORE = '''    for name in FUNCTIONS:
        need(name in actual_bodies and actual_bodies[name] == fixed_bodies[name],
             "complete SavedTensor/Threshold body must survive: " + name)
'''
AFTER = '''    _successor_alias_admission(FUNCTIONS, fixed_bodies, actual_bodies)
'''
RECEIPT_ADAPTER = HERE / "threshold_build_receipt.py"
RECEIPT_ADAPTER_SHA256 = "7c2e70140f306fe4fc5ddf976934a679db39c640c4b2035c688db2755b8b0b8b"
RECEIPT_BEFORE = "    return result, report\n"
RECEIPT_AFTER = '''    receipt_adapter = load(
        REPOSITORY / "tools/current_runtime/successor_extensions/threshold_build_receipt.py",
        "threshold_second_build_receipt_successor",
        "7c2e70140f306fe4fc5ddf976934a679db39c640c4b2035c688db2755b8b0b8b")
    return receipt_adapter.finish_derivation(original, result, report)
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
         "regular single-link original source")
    raw = path.read_bytes()
    need(sha(raw) == expected, "exact original source digest: " + str(path))
    return raw


def alias_admission(functions, fixed_bodies, actual_bodies):
    need(tuple(functions) == ("native_f32_empty_byte_offset_live", "so_saved_live",
         FUNCTION, "native_parameterized_threshold", "native_parameterized_threshold_word",
         "native_parameterized_threshold_backward", "parameterized_threshold_previous_apply_node"),
         "all seven original SavedTensor/Threshold source roles")
    for name in functions:
        if name != FUNCTION:
            need(name in actual_bodies and actual_bodies[name] == fixed_bodies[name],
                 "complete unchanged SavedTensor/Threshold body: " + name)
    before = ("fn " + FUNCTION + "(").encode()
    after = ("fn " + ALIAS + "(").encode()
    original = fixed_bodies[FUNCTION]
    need(original.count(before) == 1 and after not in original,
         "unique complete original Threshold definition")
    need(actual_bodies.get(ALIAS) == original.replace(before, after, 1),
         "entire original Threshold definition retained under its explicit alias")
    need(actual_bodies.get(FUNCTION) == read(ROUTE, ROUTE_SHA256),
         "the complete frozen Shrinks dispatcher wrapper is required")
    need(actual_bodies[ALIAS].replace(after, before, 1) == original,
         "whole original Threshold function inverse")


def derive():
    need(sys.flags.isolated and not sys.flags.optimize, "isolated enabled source predicates")
    raw = read(ORIGINAL, ORIGINAL_SHA256)
    before, after = BEFORE.encode(), AFTER.encode()
    need(raw.count(before) == 1 and after not in raw, "one exact source-admission substitution")
    adapted = raw.replace(before, after, 1)
    read(RECEIPT_ADAPTER, RECEIPT_ADAPTER_SHA256)
    receipt_before, receipt_after = RECEIPT_BEFORE.encode(), RECEIPT_AFTER.encode()
    need(adapted.count(receipt_before) == 1 and receipt_after not in adapted,
         "one explicit receipt-name derivation after the complete frozen tail derivation")
    adapted = adapted.replace(receipt_before, receipt_after, 1)
    inverse = adapted.replace(receipt_after, receipt_before, 1)
    need(adapted.count(receipt_after) == 1 and inverse.count(after) == 1
         and inverse.replace(after, before, 1) == raw,
         "whole frozen Threshold-tail helper inverse including its receipt-binding hook")
    def functions(value):
        text = value.decode()
        return {node.name: ast.get_source_segment(text, node).encode()
                for node in ast.parse(value).body if isinstance(node, ast.FunctionDef)}
    old, new = functions(raw), functions(adapted)
    changed = {"derive", "native_admission"}
    need(old.keys() == new.keys() and {name for name in old if old[name] != new[name]} == changed,
         "only the source alias and explicit receipt-name derivation hook may change")
    old_asserts = [ast.dump(node, include_attributes=False) for node in ast.walk(ast.parse(raw))
                   if isinstance(node, ast.Assert)]
    new_asserts = [ast.dump(node, include_attributes=False) for node in ast.walk(ast.parse(adapted))
                   if isinstance(node, ast.Assert)]
    need(old_asserts == new_asserts, "all original Python assertion ASTs unchanged")
    compile(adapted, "<explicit-threshold-source-alias>", "exec", dont_inherit=True, optimize=0)
    return adapted, dict(schema="heptatorch.successor-extensions.threshold-alias.v1",
        original_sha256=ORIGINAL_SHA256, adapted_sha256=sha(adapted),
        before=BEFORE, after=AFTER, whole_file_inverse_exact=True,
        receipt_hook_before=RECEIPT_BEFORE, receipt_hook_after=RECEIPT_AFTER,
        receipt_adapter_path=str(RECEIPT_ADAPTER), receipt_adapter_sha256=RECEIPT_ADAPTER_SHA256,
        changed_definitions=sorted(changed),
        unchanged_definition_sha256={name: sha(body) for name, body in old.items() if name not in changed},
        preserved_assertion_ASTs=len(old_asserts), original_matrix_cases=9680,
        original_control_positions=158, original_source_roles=7, exact_unchanged_source_bodies=6,
        explicit_function=FUNCTION, exact_original_function_alias=ALIAS,
        wrapper_path=str(ROUTE), wrapper_sha256=ROUTE_SHA256,
        whole_actual_successor_source_admission_still_mandatory=True,
        original_numerical_and_owner_predicates_changed=False,
        original_formal_failure_reclassified=False, native_execution_performed=False)


def module(output):
    raw, proof = derive()
    output = Path(output)
    executed = output / "executed-threshold-source-successor.py"
    with executed.open("xb") as stream:
        stream.write(raw)
    with (output / "threshold-source-derivation.json").open("x") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    result = types.ModuleType("successor_extensions_explicit_threshold_source")
    # Dependency resolution remains at the immutable original source role.
    result.__dict__.update(__file__=str(ORIGINAL), _successor_alias_admission=alias_admission)
    sys.modules[result.__name__] = result
    exec(compile(raw, str(executed), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result
