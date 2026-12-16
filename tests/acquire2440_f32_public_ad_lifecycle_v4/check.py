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
assert hashlib.sha256(_admission_raw).hexdigest() == "ea508d28b2efb1dca094d0665c303896c568a1715651afc5236c94d691d4bded"
_admission_spec = importlib.util.spec_from_file_location("capacity2409_F32_lifecycle_exact_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

native = admission.load(HERE / "native.py", "f32_lifecycle_complete_preflight_native",
                        "f9761f3e4ee17b7f8c34d7eaeb33f61821ec8021c4ac513afb12067bb565c22c")
lifecycle, derive, fixtures = native.lifecycle, native.derive, native.cases


def workspace_controls():
    """Exercise the real independent Owner decoders on complete byte fixtures and corruptions."""
    base = lifecycle.observer.base
    slots, pool = 8, 262144
    start = base.BASE + 144 + 552 * slots
    original = bytearray(start + pool)

    def put(raw, at, value):
        __import__("struct").pack_into("<Q", raw, at, value)

    def table_at(kind, slot, field=0):
        return base.BASE + 128 + ((kind - 1) * slots + slot - 1) * 64 + field * 8

    def token(kind, slot):
        return (1 << 32) | (kind << 24) | slot

    def row(raw, kind, slot, words):
        __import__("struct").pack_into("<8Q", raw, table_at(kind, slot), *words)

    def node_at(index, field=0):
        return start + index * 672 + field * 8

    put(original, base.BASE + 16, slots)
    put(original, base.BASE + 24, pool)
    put(original, 8, 2)
    put(original, 4096, base.TAG)
    put(original, 6144, token(6, 1))
    row(original, 2, 1, (1, 1, 0, 172032, 172032, 1, 1, 0))
    row(original, 6, 1, (1, 1, token(2, 1), 1, 0, 0, 0, 0))
    row(original, 2, 2, (1, 1, 172032, 48, 48, 1, 1, 0))
    row(original, 6, 2, (1, 1, token(2, 2), 1, 0, 0, 0, 0))
    row(original, 2, 3, (1, 1, 172080, 48, 48, 1, 1, 0))
    row(original, 3, 1, (1, 1, 0, 1, 0, 0, 0, 0))
    row(original, 1, 1, (1, 1, token(2, 3), token(3, 1), 0, 48, 1, 0))
    words = [0] * 84
    words[0:3] = (2, 12, base.TAG + 172080)
    words[4], words[8] = 1, 1
    words[12:14], words[16:18] = (3, 4), (4, 1)
    words[20], words[24], words[25], words[27], words[28] = \
        base.TAG + 172032, token(1, 1), 1, token(2, 3), token(3, 1)
    words[30], words[32], words[38], words[40] = 1, token(6, 2), 1, 1
    __import__("struct").pack_into("<84Q", original, node_at(1), *words)
    original[start + 172080:start + 172128] = bytes(range(48))
    original = bytes(original)

    def decode(raw):
        memory, tables = lifecycle.observer.Memory(raw), lifecycle.s.observer.Memory(raw)
        complete = {kind: tables.live_rows(kind) for kind in range(1, 9)}
        nodes = {index: memory.node(index) for index in range(1, memory.q(8))
                 if memory.node(index)[38]}
        data = lifecycle.collections.Counter(value[2] for value in complete[1].values())
        versions = lifecycle.collections.Counter(value[3] for value in complete[1].values())
        return lifecycle.resource_census(memory, tables, complete, nodes, data, versions)

    positive = {"independent-workspace": decode(original)}
    admission.need(positive["independent-workspace"]["workspaces"]["1"]["physical_hex"] == "00" * 48
                   and positive["independent-workspace"]["complete_Storage_references"] ==
                       {str(token(2, 2)): 1, str(token(2, 3)): 1},
                   "all actual workspace bytes and both independent exact strong owners")

    empty = bytearray(original)
    put(empty, node_at(1, 1), 0)
    put(empty, node_at(1, 12), 0)
    put(empty, table_at(2, 2, 3), 0)
    put(empty, table_at(2, 2, 4), 0)
    positive["empty-workspace"] = decode(bytes(empty))
    admission.need(positive["empty-workspace"]["workspaces"]["1"]["physical_hex"] == "",
                   "a live zero-length private allocation retains its exact Buffer and Storage owners")

    adopted = bytearray(original)
    put(adopted, node_at(1, 20), base.TAG + 172080)
    put(adopted, table_at(6, 2, 2), token(2, 3))
    put(adopted, table_at(2, 2, 1), 0)
    put(adopted, table_at(2, 3, 5), 2)
    positive["data-and-workspace-shared-Storage"] = decode(bytes(adopted))
    admission.need(positive["data-and-workspace-shared-Storage"]["complete_Storage_references"] ==
                       {str(token(2, 3)): 2}
                   and positive["data-and-workspace-shared-Storage"]["workspaces"]["1"]["physical_hex"]
                       == bytes(range(48)).hex(),
                   "an adopted data Storage requires both exact real reverse owners and all physical bytes")

    reclaimed = bytearray(original)
    for kind, slot in ((1, 1), (2, 2), (2, 3), (3, 1), (6, 2)):
        put(reclaimed, table_at(kind, slot, 1), 0)
    put(reclaimed, node_at(1, 20), 0)
    put(reclaimed, node_at(1, 32), 0)
    put(reclaimed, node_at(1, 38), 0)
    positive["only-permanent-pages-after-reclamation"] = decode(bytes(reclaimed))
    admission.need(not positive["only-permanent-pages-after-reclamation"]["workspaces"]
                   and not positive["only-permanent-pages-after-reclamation"]["complete_Storage_references"]
                   and not positive["only-permanent-pages-after-reclamation"]["complete_Version_references"],
                   "the complete reclaimed resource population contains exactly permanent descriptor pages")

    mutations = {
        "missing-pointer": ((node_at(1, 20), 0),),
        "missing-Buffer": ((node_at(1, 32), 0),),
        "non-F32-descriptor": ((node_at(1, 72), 5),),
        "non-gradient-descriptor": ((node_at(1, 4), 0),),
        "wrong-logical-length": ((node_at(1, 1), 13),),
        "wrong-Owner-relative-pointer": ((node_at(1, 20), base.TAG + 172033),),
        "wrong-Buffer-reference-count": ((table_at(6, 2, 3), 2),),
        "unrelated-Buffer-metadata": ((table_at(6, 2, 4), 4),),
        "expired-workspace-Storage": ((table_at(2, 2, 7), 1),),
        "wrong-implicit-weak-reference": ((table_at(2, 2, 6), 2),),
        "unowned-Storage-strong-reference": ((table_at(2, 2, 5), 2),),
        "wrong-workspace-capacity": ((table_at(2, 2, 4), 64),),
        "wrong-workspace-length": ((table_at(2, 2, 3), 44),),
        "Buffer-Storage-pointer-redirection": ((table_at(6, 2, 2), token(2, 3)),),
        "missing-live-Buffer-row": ((table_at(6, 2, 1), 0),),
        "missing-live-Storage-row": ((table_at(2, 2, 1), 0),),
        "unowned-data-strong-reference": ((table_at(2, 3, 5), 2),),
        "unowned-Version-reference": ((table_at(3, 1, 3), 2),),
        "incorrect-Buffer-generation": ((table_at(6, 2, 0), 2),),
        "incorrect-Storage-generation": ((table_at(2, 2, 0), 2),),
        "unaligned-workspace-extent": ((table_at(2, 2, 2), 172033),
                                       (node_at(1, 20), base.TAG + 172033)),
        "workspace-outside-pool": ((table_at(2, 2, 2), pool - 32),
                                   (node_at(1, 20), base.TAG + pool - 32)),
        "undeclared-Buffer": ((table_at(6, 3, 0), 1), (table_at(6, 3, 1), 1),
                              (table_at(6, 3, 2), token(2, 2)), (table_at(6, 3, 3), 1)),
        "undeclared-Storage": ((table_at(2, 4, 0), 1), (table_at(2, 4, 1), 1),
                               (table_at(2, 4, 5), 1), (table_at(2, 4, 6), 1)),
        "undeclared-Version": ((table_at(3, 2, 0), 1), (table_at(3, 2, 1), 1),
                               (table_at(3, 2, 3), 1)),
        "undeclared-weak-table-row": ((table_at(4, 1, 0), 1), (table_at(4, 1, 1), 1)),
    }
    rejected = []
    for label, updates in mutations.items():
        changed = bytearray(original)
        for at, value in updates:
            put(changed, at, value)
        try:
            decode(bytes(changed))
        except (ValueError, AssertionError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("accepted actual Owner byte corruption: " + label)
    duplicate = bytearray(original)
    duplicate[node_at(2):node_at(2) + 672] = original[node_at(1):node_at(1) + 672]
    put(duplicate, 8, 3)
    try:
        decode(bytes(duplicate))
    except (ValueError, AssertionError, KeyError):
        rejected.append("duplicate-workspace-descriptor-owner")
    else:
        raise AssertionError("accepted one private workspace held by two live descriptors")
    admission.need(len(positive) == 4 and len(rejected) == len(set(rejected)) == 27
                   and decode(original) == positive["independent-workspace"],
                   "all27 actual Owner byte corruptions refused and all original fixture bytes unchanged")
    return dict(schema="heptatorch.f32-workspace-decoder-byte-controls.v3",
        actual_primitive_and_full_Owner_reader_classes_used=True,
        synthetic_complete_Owner_fixtures=True, actual_native_evidence=False,
        complete_fixture=admission.gate_identity(original), positive=positive,
        rejected_controls=rejected, rejected_control_count=len(rejected),
        native_executed=False, Torch_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.dont_write_bytecode, "host Python -I -S -B")
    own = {path.name for path in HERE.iterdir() if path.is_file()}
    admission.need(own == set(admission.OWN_FILES), "complete twenty-one-file acquire2440 owned-v4 lifecycle gate census")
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
    workspace_byte_controls = workspace_controls()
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
        ("complete-workspace-ownership", lifecycle, lifecycle.resource_census),
        ("complete-frozen-v2-admission", native.admission.core, native.admission.core.bind),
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
    admission.need(len(controls) == len(set(controls)) == 29
                   and native.predicates() == predicates and derive.derive_all() == proof
                   and derive.assert_actual_module(native) == entry_code
                   and lifecycle.wire_abi() == payload_abi
                   and derive.code_reference_stability() == code_stability
                   and derive.code_constant_controls() == constant_controls
                   and workspace_controls() == workspace_byte_controls
                   and admission.successor_source_proof() == successor_proof,
                   "all27 original and two added actual-CodeType controls refused, all27 byte controls refused, and full originals restored")
    gate = admission.current_binding()
    inputs = gate.Inputs()
    identities = admission.source_inventory(inputs)
    result = dict(schema="heptatorch.f32-public-ad-v2.lifecycle720-source-admission.v1",
        status="PASS_F32_V2_LIFECYCLE720_SOURCE_AND_ABI_ADMISSION_EXPLICIT_OWNERSHIP_V4",
        source_inverses=proof, actual_predicates=predicates, actual_native_entry_code=entry_code,
        complete_gate_source_inverse=successor_proof,
        actual_payload_abi=payload_abi, coverage=coverage, parsed_sources=parsed,
        complete_CodeType_reference_stability=code_stability, complete_typed_constant_controls=constant_controls,
        own_python_source_count=len(parsed), rejected_controls=controls,
        complete_workspace_byte_controls=workspace_byte_controls,
        complete_current_negative_source=admission.gate_identity((HERE / "negative.py").read_bytes()),
        negative_host_reader_budget=dict(original_seconds=180,current_seconds=1800,outer_supervision_seconds=2400,
            complete_original_negative_inverse=True,native_request_and_memory_limits_changed=False),
        all27_original_source_code_and_ABI_controls_preserved=True,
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
