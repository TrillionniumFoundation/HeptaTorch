#!/usr/bin/env python3
"""Admit all720 lifetime inputs, six whole-source inverses and real original Payload/code boundaries before bootstrap."""
import argparse
import ast
import copy
import json
import math
import sys

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "ccdc1630b42e74660b2a5f9251e775cf4758c97f0f97a89b5210e319bdf36f43"
_admission_spec = importlib.util.spec_from_file_location("capacity2409_F32_lifecycle_exact_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

native = admission.load(HERE / "native.py", "f32_lifecycle_complete_preflight_native",
                        "2bc772ee5b75e558afb5d9fab405059ff3ffa8adc34f90eec51da039499ea4f7")
lifecycle, derive, fixtures = native.lifecycle, native.derive, native.cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.dont_write_bytecode, "host Python -I -S -B")
    own = {path.name for path in HERE.iterdir() if path.is_file()}
    admission.need(own == set(admission.OWN_FILES), "complete eighteen-file capacity2409 lifecycle gate census")
    parsed = []
    for name in admission.OWN_FILES:
        if name.endswith(".py"):
            raw = (HERE / name).read_bytes()
            ast.parse(raw, filename=str(HERE / name))
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            parsed.append(name)
    admission.need(len(parsed) == 15, "all fifteen complete current Python files parsed")
    for relative, expected in admission.ORIGINAL_PINS.items():
        admission.need(admission.sha((ROOT / relative).read_bytes()) == expected,
                       "every entire pinned predecessor: " + relative)
    proof, predicates = derive.derive_all(), native.predicates()
    successor_proof = admission.successor_source_proof()
    entry_code = derive.assert_actual_module(native)
    payload_abi = lifecycle.wire_abi()
    code_stability = derive.code_reference_stability()
    constant_controls = derive.code_constant_controls()
    admission.need(lifecycle.Runner.call is lifecycle.original.s.Runner.call
                   and lifecycle.Runner.owner is lifecycle.original.s.Runner.owner
                   and lifecycle.Runner.finish is lifecycle.original.s.Runner.finish
                   and lifecycle.Replay.call is lifecycle.original_replay.Replay.call
                   and lifecycle.Replay.owner is lifecycle.original_replay.Replay.owner
                   and lifecycle.Replay.finish is lifecycle.original_replay.Replay.finish
                   and lifecycle.compare is lifecycle.original.compare,
                   "actual complete original transport, physical reader and numerical comparator methods")
    recipes = fixtures.cases()
    coverage = fixtures.coverage(recipes)
    admission.need(coverage["cases"] == 720 and coverage["actual_reference_backwards"] == 4320
                   and coverage["native_rolled_back_backward_requests"] == 2160
                   and coverage["full_native_lifetime_phases"] == 12960
                   and sum(row["pattern"] != "nested_view_triangle" for row in recipes) == 540,
                   "complete original three-pattern boundary plan plus180 true nested-view trajectories")
    for row in recipes:
        admission.need(len(row["input"]["shape"]) == len(row["view"]["shape"]) == row["rank"]
                       and len(fixtures.phase_names(row)) == 18 and len(row["keeps"]) == 6,
                       "exact rank and lifetime phase population")
        view = row["view"]
        if math.prod(view["shape"]):
            end = view["offset"] + sum((extent - 1) * stride
                                       for extent, stride in zip(view["shape"], view["strides"]))
            admission.need(0 <= end < math.prod(row["input"]["shape"]),
                           "every declared view remains in both full leaf and independent pre-triangle Storage")
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    controls = []

    def rejected(label, function):
        try:
            function()
        except (ValueError, AssertionError, KeyError, TypeError, SyntaxError):
            controls.append(label)
        else:
            raise AssertionError("accepted actual source or callable corruption: " + label)

    for name, row in ledger["entries"].items():
        original = (ROOT / row["parent_path"]).read_bytes()
        rejected("truncated-complete-" + name,
                 lambda name=name, row=row, original=original: derive.apply(name, original[:-1], row))
        rejected("appended-complete-" + name,
                 lambda name=name, row=row, original=original: derive.apply(name, original + b"\n", row))
        changed = copy.deepcopy(row)
        if changed["edits"]:
            changed["edits"][0]["after"] += " changed"
        else:
            changed["derived_sha256"] = "0" * 64
        rejected("changed-whole-derivation-" + name,
                 lambda name=name, changed=changed, original=original: derive.apply(name, original, changed))
    actual_functions = (
        ("original-numeric-comparator", lifecycle.original, lifecycle.original.compare),
        ("original-live-transport", lifecycle.original.s, lifecycle.original.s.Runner.call),
        ("original-physical-frame-reader", lifecycle.original_replay, lifecycle.original_replay.Replay.call),
        ("original-physical-EOF-and-CAS", lifecycle.original_replay, lifecycle.original_replay.Replay.finish),
        ("explicit-private-Owner-decoder", lifecycle.observer, lifecycle.observer.Memory.tensor),
        ("complete-current-lifetime", lifecycle, lifecycle.execute),
        ("full-actual-reference-byte-projection", lifecycle.reader, lifecycle.reader.validate_snapshot),
    )
    for label, module, function in actual_functions:
        old_code = function.__code__
        try:
            function.__code__ = (lambda *args, **kwargs: None).__code__
            rejected("changed-actual-CodeType-" + label,
                     lambda module=module: derive.assert_actual_module(module))
        finally:
            function.__code__ = old_code
    path = ROOT / "tests/differentiable_view_native_review/protocol.py"
    foreign = admission.load(path, "f32_lifecycle_foreign_source_identical_Payload",
                             admission.ORIGINAL_PINS[path.relative_to(ROOT).as_posix()])
    admission.need(foreign.Payload is not lifecycle.s.wire.Payload,
                   "a distinct actual import has a different Payload class despite identical source")
    rejected("foreign-Payload-in-actual-reader",
             lambda: lifecycle.original_replay.s.wire.packet([(1, foreign.Payload(b"raw", 4))]))
    rejected("actual-Payload-in-foreign-reader",
             lambda: foreign.packet([(1, lifecycle.s.wire.Payload(b"raw", 4))]))
    admission.need(len(controls) == len(set(controls)) == 27
                   and native.predicates() == predicates and derive.derive_all() == proof
                   and derive.assert_actual_module(native) == entry_code
                   and lifecycle.wire_abi() == payload_abi
                   and derive.code_reference_stability() == code_stability
                   and derive.code_constant_controls() == constant_controls,
                   "all27 whole-source/actual-CodeType/Payload controls refused and complete originals restored")
    gate = admission.current_binding()
    inputs = gate.Inputs()
    identities = admission.source_inventory(inputs)
    result = dict(schema="heptatorch.f32-public-ad-v2.lifecycle720-source-admission.v1",
        status="PASS_F32_V2_LIFECYCLE720_SOURCE_AND_ABI_ADMISSION",
        source_inverses=proof, actual_predicates=predicates, actual_native_entry_code=entry_code,
        complete_gate_source_inverse=successor_proof,
        actual_payload_abi=payload_abi, coverage=coverage, parsed_sources=parsed,
        complete_CodeType_reference_stability=code_stability, complete_typed_constant_controls=constant_controls,
        own_python_source_count=len(parsed), rejected_controls=controls,
        rejected_source_code_and_ABI_control_count=len(controls), complete_producer_identities=identities,
        complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
        original_transport_replay_and_numeric_methods_unchanged=True,
        native_executed=False, torch_executed=False, runtime_qualified=False,
        numerical_lifetimes_require_actual_execution=True, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in
        ("status", "own_python_source_count", "rejected_source_code_and_ABI_control_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
