#!/usr/bin/env python3
"""Compose private partial58 accumulation semantics onto exact joint3323."""
import argparse
import ast
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=10883846, sha256="8b484a36d4e21f2b016b910b26282ae1dad67efea415106ccdf354f78de5c73c")
CHANGED = {"ranknf64partial_unary", "ranknf64partial_execute",
           "ranknf64partial_apply", "ranknf64partial_matmul"}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(name):
    path = HERE / name
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated source gate")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    index_raw = (HERE / "source-index.json").read_bytes()
    index = json.loads(index_raw)
    need({p.name for p in HERE.iterdir() if p.is_file()} == set(index["files"]) | {"source-index.json"},
         "complete frozen producer inventory")
    for name, wanted in index["files"].items():
        raw = (HERE / name).read_bytes()
        need(pin(raw) == wanted, "whole frozen producer file " + name)
        if name.endswith(".py"):
            ast.parse(raw, filename=str(HERE / name))
    C, S, B, E = (load(name) for name in
        ("basis-call-checker.py", "basis-source-checker.py", "basis-hia-dsl.py", "emit.py"))
    parent = C.read(args.parent)
    need(pin(parent) == PARENT, "whole exact joint3323 source")
    old = C.functions(parent.decode())
    need(len(old) == 3323 and E.PREFIX not in parent.decode(), "entire original function census")
    new, replaced, inverses = E.emit(B, old)
    need(len(new) == 11 and set(replaced) == CHANGED, "eleven private helpers and four exact replacements")
    current = {**old, **new, **replaced}
    for name, body in {**new, **replaced}.items():
        S.check_function(name, body.encode())
    calls = C.check_calls(old, current)
    source = parent.decode()
    replacements = {}
    for name, body in replaced.items():
        need(source.count(old[name]) == 1, "unique entire original body " + name)
        replacements[name] = dict(original_offset=parent.decode().index(old[name]),
            original=old[name], replacement=body,
            original_identity=pin(old[name]), replacement_identity=pin(body))
        source = source.replace(old[name], body, 1)
    appended = "".join(new.values())
    source += appended
    need(C.functions(source) == current and len(current) == 3334, "entire emitted source equals checked function map")
    recovered = source[:-len(appended)]
    for name, body in replaced.items():
        need(recovered.count(body) == 1, "unique entire replacement inverse")
        recovered = recovered.replace(body, old[name], 1)
    need(recovered.encode() == parent, "every byte of the complete original joint3323 source recovered")
    for name in set(old) - CHANGED:
        need(current[name] == old[name], "all 3319 untouched original function bodies")
    protected = ("partial_command", "backward_command", "command", "entry", "ua2019_entry",
        "ranknf64partial_previous_partial_command", "ranknmmad3128_contribution",
        "ranknmmad3128_prepare_layout", "ranknmmad3128_accumulate", "ranknf64suffix_step",
        "gradient_assign", "gradient_object_command", "graph_saved_check",
        "release_backward_saved_body", "finish_command", "so_audit")
    for name in protected:
        need(current[name] == old[name], "protected complete existing body " + name)
    for name, wanted in index["files"].items():
        need(pin(C.read(HERE / name)) == wanted, "whole producer input unchanged")
    need(C.read(args.parent) == parent and (HERE / "source-index.json").read_bytes() == index_raw,
         "entire original parent and source inventory unchanged")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_text(source)
    delta = "".join(replaced.values()) + appended
    (args.output / "complete-delta.hepta").write_text(delta)
    inverse = dict(schema="heptatorch.partial3334.whole-parent-inverse.v1", parent=PARENT,
        source=pin(source), restored_parent=pin(recovered), replacements=replacements,
        append_order=list(new), appended=pin(appended), complete_parent_inverse=True)
    save(args.output / "whole-parent-inverse.json", inverse)
    report = dict(schema="heptatorch.partial3334.private-gradient-version.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", parent=PARENT, source=pin(source), functions=3334,
        added=list(new), changed=sorted(replaced), untouched_functions=3319,
        complete_parent_inverse=True, all_new_and_changed_SSA_checked=True,
        all_call_arities_and_DAG_checked=True, external_calls=calls, source_inputs=index,
        source_index=pin(index_raw), whole_delta=pin(delta),
        whole_parent_inverse=pin((args.output / "whole-parent-inverse.json").read_bytes()),
        complete_specialization_and_wrapper_inverses=inverses,
        protected_function_pins={name:pin(old[name]) for name in protected},
        scope="Private F64 partial58 InputBuffer first-gradient ownership and leaf-layout commits on exact joint3323",
        private_scratch_bytes="24 + 40 * (root + 1)", first_buffer_ownership_tracked=True,
        inplace_private_add_bumps_actual_VersionCounter=True,
        out_of_place_private_add_allocates_fresh_Storage_and_VersionCounter=True,
        private_allocator_checks_complete_unbound_gradients=True,
        original_public_suffix_allocator_and_admission_unchanged=True,
        leaf_layout_contract_applied_after_fan_in=True,
        actual_matmul_view_transpose_and_same_rank_reduction_routes_distinguished=True,
        ordinary57_unchanged=True, public_dispatch_unchanged=True,
        original_ready_heap_and_history_priority_reused=True,
        Saved_and_Owner_primitives_unchanged=True, active_retain_grad_still_refused=True,
        original_math_kernels_unchanged=True, reference_oracle_changed=False,
        all_inputs_unchanged=True, native_built=False, native_executed=False,
        numerically_qualified=False, full_supported_domain_qualified=False,
        full_pytorch_rewrite_complete=False)
    save(args.output / "source-admission.json", report)
    for name in ("source-admission.json", "whole-parent-inverse.json", "complete-delta.hepta"):
        raw = (args.output / name).read_bytes()
        for index, offset in enumerate(range(0, len(raw), 60000)):
            (args.output / (name + ".part-" + str(index))).write_bytes(raw[offset:offset + 60000])
    print(json.dumps({key:report[key] for key in
        ("status", "source", "functions", "added", "changed", "untouched_functions", "whole_delta")}),
        flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
