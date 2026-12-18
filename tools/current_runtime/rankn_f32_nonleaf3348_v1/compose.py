#!/usr/bin/env python3
"""Compose F32 nonleaf unary, backward57 and backward58 on exact3335."""
import argparse
import ast
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=10930800, sha256="07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad")

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    raw = raw.encode() if isinstance(raw, str) else raw
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / name)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated producer with all source checks enabled")
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    C, S, B, E = (load(n) for n in
        ("basis-call-checker.py", "basis-source-checker.py", "basis-hia-dsl.py", "emit.py"))
    K = load("basis-ssa-slot-checker.py")
    index_raw = C.read(HERE / "source-index.json")
    index = json.loads(index_raw)
    need(all(f.is_file() and not f.is_symlink() for f in HERE.iterdir()) and
         {f.name for f in HERE.iterdir()} == set(index["files"]) | {"source-index.json"},
         "every frozen producer input is an explicit ordinary file")
    for name, wanted in index["files"].items():
        raw = C.read(HERE / name)
        need(pin(raw) == wanted, "whole frozen source input " + name)
        if name.endswith(".py"):
            ast.parse(raw, filename=str(HERE / name))
    parent = C.read(a.parent)
    need(pin(parent) == PARENT, "all bytes of exact current3335 parent")
    old = C.functions(parent.decode())
    need(len(old) == 3335 and E.PREFIX not in parent.decode() and E.MATH not in parent.decode(),
         "complete current3335 function census and fresh numerical namespaces")
    mathematical_raw = C.read(HERE / "math-kernels.hepta")
    mathematical = C.functions(mathematical_raw.decode())
    need("".join(mathematical.values()).encode() == mathematical_raw,
         "every mathematical source byte belongs to an explicit whole function")
    provenance = json.loads(C.read(HERE / "math-provenance.json"))
    need(provenance["parent"] == PARENT and provenance["kernels"] == pin(mathematical_raw)
         and provenance["source_only"] is True and provenance["fixed_reference_not_changed"] is True,
         "frozen mathematical source provenance does not claim numerical qualification")
    new, changed, specializations = E.emit(B, old, mathematical)
    need(len(new) == 13 and set(changed) == E.CHANGED, "exact13 additions and12 replacements")
    current = {**old, **new, **changed}
    slots = {}
    for name, body in current.items():
        S.check_function(name, body.encode())
        highest = K.highest_slot(body.encode())
        need(highest <= 2047, ("actual native SSA slot ceiling", name, highest))
        slots[name] = highest
    calls = C.check_calls(old, current)
    source = parent.decode()
    replacements = {}
    for name, body in changed.items():
        need(source.count(old[name]) == 1, "one entire old body " + name)
        replacements[name] = dict(original_offset=parent.decode().index(old[name]),
            original=old[name], replacement=body, original_identity=pin(old[name]),
            replacement_identity=pin(body))
        source = source.replace(old[name], body, 1)
    appended = "".join(new.values())
    source += appended
    need(C.functions(source) == current and len(current) == 3348,
         "all emitted source equals the complete checked function map")
    recovered = source[:-len(appended)]
    for name, body in changed.items():
        need(recovered.count(body) == 1, "one whole changed-body inverse")
        recovered = recovered.replace(body, old[name], 1)
    need(recovered.encode() == parent, "every original header, separator and function byte recovered")
    for name in set(old) - E.CHANGED:
        need(current[name] == old[name], "all3323 unrelated original functions unchanged")
    protected = (
        "command", "command_argument", "entry", "ua2019_entry", "unary", "backward_command",
        "ranknf64suffix_forward_fill", "ranknf64suffix_forward_word", "ranknf64suffix_step_allocate",
        "ranknf64partialversion_allocate", "ranknf64partialversion_matmul_owned",
        "ranknf64partialversion_deposit", "ranknf64partial_execute", "ranknf64partial_run",
        "ranknf64partial_apply", "ranknf64partial_check", "ranknf64partial_edges",
        "ranknf64double_inner", "ranknf64double_inner_node",
        "u1524_rankn_fill_lookup", "u1524_rankn_fill_admit", "ranknf64prefix_contains",
        "ranknmmad3128_contribution", "ranknmmad3128_accumulate", "ranknmmad3128_accumulate_fill",
        "ranknmmad3128_seed", "ranknmmad3128_gradient", "ranknmmad3128_shape_equal",
        "graph_saved_check", "release_backward_saved_body", "bump_version", "finish_command", "so_audit",
    )
    for name in protected:
        need(current[name] == old[name], "complete protected original body " + name)
    for name, wanted in index["files"].items():
        need(pin(C.read(HERE / name)) == wanted, "whole source input unchanged")
    need(C.read(a.parent) == parent and C.read(HERE / "source-index.json") == index_raw,
         "whole parent and source index unchanged")
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "aggregate.hepta").write_text(source)
    delta = "".join(changed.values()) + appended
    (a.output / "complete-delta.hepta").write_text(delta)
    inverse = dict(schema="heptatorch.rankn-f32-nonleaf3348.whole-parent-inverse.v1", parent=PARENT,
        source=pin(source), restored_parent=pin(recovered), replacements=replacements,
        append_order=list(new), appended=pin(appended), complete_parent_inverse=True)
    save(a.output / "whole-parent-inverse.json", inverse)
    report = dict(schema="heptatorch.rankn-f32-nonleaf3348.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT, source=pin(source), functions=3348, added=list(new), changed=sorted(changed),
        untouched_functions=3323, source_inputs=index, source_index=pin(index_raw),
        mathematical_source=pin(mathematical_raw), mathematical_provenance=provenance,
        whole_delta=pin(delta), whole_parent_inverse=pin(C.read(a.output / "whole-parent-inverse.json")),
        complete_parent_inverse=True, complete_body_specializations=specializations,
        all3348_function_SSA_checked=True, original_native_highest_SSA_slot_limit=2047,
        actual_source_highest_SSA_slot=max(slots.values()),
        whole_call_arities_and_DAG_checked=True, external_calls=calls,
        protected_function_pins={name:pin(old[name]) for name in protected},
        intended_dtype=0, intended_rank_interval=[5,64], unary_operations=[14,15],
        backward_protocols=[57,58], dtype0_four_byte_loads_and_stores=True,
        every_F32_VJP_arithmetic_step_uses_F32_word_math=True,
        no_F64_then_final_cast_substitute=True, every_F64_numerical_body_preserved=True,
        original_Saved_Version_Owner_and_ready_queue_primitives_unchanged=True,
        original_public_57_transaction_ABI_preserved=True,
        original_partial58_node_commit_and_runtime_error_ABI_preserved=True,
        private_allocator_full_gradient_and_binding_checks_preserved=True,
        original_fill_outer_guards_preserved=True, active_retain_grad_still_refused=True,
        F32_matmul_to_matmul_guards_not_expanded=True,
        all_inputs_unchanged=True, native_built=False, native_executed=False,
        numerically_qualified=False, full_supported_domain_qualified=False,
        full_pytorch_rewrite_complete=False)
    save(a.output / "source-admission.json", report)
    for filename in ("source-admission.json", "complete-delta.hepta", "whole-parent-inverse.json"):
        raw = C.read(a.output / filename)
        for i, at in enumerate(range(0, len(raw), 60000)):
            (a.output / (filename + ".part-" + str(i))).write_bytes(raw[at:at+60000])
    print(json.dumps({k:report[k] for k in ("status","source","functions","added","changed","whole_delta")}),flush=True)

if __name__ == "__main__":
    main()
