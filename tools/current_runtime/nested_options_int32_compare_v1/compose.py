#!/usr/bin/env python3
"""Reexecute complete acquire2440 and add four private signed32 comparison functions."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2444
PARENT_FUNCTIONS = 2440
PREFIX = "hianestedint32compare"
PARENT_PREFIX = "hianestedint32publicadacquire"
ARGUMENTS = ("parent", "parent_admission")
CHANGED = ("rankn_i64_compare_command",)
ADDED = ("rankn_int32_compare_combine", "rankn_int32_compare_fill",
         "rankn_int32_compare_tensor", "rankn_int32_compare_dispatch")
MODULES = {
    "nested_options_int32_public_ad_acquire_v1/compose.py": "e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303",
    "rankn_int32_compare_v1/patch.py": "0beb86f328997ec2156ebe507ee422920092572d88d4456402fd15f339702c26",
    "rankn_int32_compare_v1/kernels.hepta": "fa646523bf0cac28e01161a0948c0a4a856bee47fe9b6bf31c73786be8f82097",
    "rankn_int32_compare_v1/command.hepta": "b2f79542c62b9ad2e0b5f7dd841f652868bb41a3134cf61914ad35d656510263",
    "rankn_int32_compare_v1/source-edits.json": "24cbd1872d52bad87015084cc68ae572da424a6f48b53780c83d07c40451d12d",
    "rankn_int32_compare_v1/README.md": "f86549d1099b26a72504b8b5d0fc43c17e54fe36615d63e48580c3c7288785c5",
    "rankn_int32_compare_v1/PROTOCOL.md": "852d9f6e7bb01b525058e088e4e5d14500586a182ef55f0bebb65fb6152e7005",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2444 Int32 comparison successor: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "every complete input stable throughout reading")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "entire imported source producer unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed source input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "unchanged repeated complete input")
        return raw
    return inputs, capture

def layers(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    parent = load(CURRENT / "nested_options_int32_public_ad_acquire_v1/compose.py",
                  "int32compare2444_complete_original_acquire2440")
    patch = load(CURRENT / "rankn_int32_compare_v1/patch.py",
                 "int32compare2444_four_private_bodies")
    need(parent.FUNCTIONS == PARENT_FUNCTIONS and parent.PREFIX == PARENT_PREFIX
         and parent.ARGUMENTS == ARGUMENTS and parent.HEADER == HEADER
         and patch.FUNCTIONS == FUNCTIONS and patch.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and patch.PARENT_PROFILE == "nestedint32publicadacquire_2440"
         and tuple(patch.CHANGED) == CHANGED and tuple(patch.ADDED) == ADDED
         and patch.HEADER == HEADER,
         "exact complete acquire2440 constructor and precisely four private comparison functions")
    return parent, patch


def modules(capture):
    parent, patch = layers(capture)
    return parent.modules(capture)


def check_sources():
    inputs, capture = capturing()
    parent, patch = layers(capture)
    previous, extension = parent.check_sources(), patch.check_sources()
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source-controls.v1"
         and previous["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_CONTROLS"
         and previous["functions"] == PARENT_FUNCTIONS
         and previous["complete_original2440_source_inverse_still_required"]
         and previous["complete_original_clone_planner_and_Owner10_19_preserved"]
         and previous["complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved"]
         and previous["all_original_resource_limits_and_numerical_populations_required"]
         and previous["direct_noncontiguous_leaf_implementation_still_missing"]
         and previous["source_only"] and not previous["native_built"]
         and not previous["native_executed"] and not previous["actual_Torch_executed"]
         and not previous["runtime_qualified"],
         "all complete acquire2440 source controls and original same-image obligations")
    need(extension["schema"] == "heptatorch.int32-compare.static-source.v1"
         and extension["status"] == "PASS_COMPLETE_INT32_COMPARE_SOURCE_INVERSES"
         and extension["functions"] == FUNCTIONS and extension["parent_functions"] == PARENT_FUNCTIONS
         and extension["parent_profile"] == "nestedint32publicadacquire_2440"
         and extension["changed_functions"] == list(CHANGED)
         and extension["added_functions"] == list(ADDED) and extension["new_opcodes"] == []
         and extension["whole_original_function_inverses"] == 4
         and extension["complete_original_I64_bodies"] == 12
         and extension["complete_existing_layout_and_constructor_bodies"] == 7
         and extension["existing_four_byte_available_inverse"]
         and extension["fixed_parent_helpers"] == 19
         and extension["rejected_source_control_count"] == 9
         and extension["complete_prior_unary_source"]["rejected_source_control_count"] == 7
         and extension["old_I64_math_and_layout_unchanged"]
         and extension["complete_parent_reconstruction_required"]
         and extension["source_only"] and not extension["parent_reconstructed_by_this_patch"]
         and not extension["native_executed"] and not extension["actual_Torch_executed"]
         and not extension["runtime_qualified"],
         "complete original comparison inverses, nine controls and all prior unary controls")
    for report in (previous, extension):
        for path, fact in report["inputs"].items():
            capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged")
    return dict(schema="heptatorch.nested-options-int32-compare.source-controls.v1",
        status="PASS_COMPLETE2444_INT32_COMPARE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        complete_original_acquire2440_source_controls=previous,
        complete_int32_comparison_source_controls=extension,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        complete_original2440_source_inverse_still_required=True,
        original_I64_comparison_math_and_Bool_layout_unchanged=True,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved=True,
        all_original_resource_limits_and_numerical_populations_required=True,
        direct_noncontiguous_leaf_implementation_still_missing=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    previous, patch = layers(capture)
    original = json.loads(capture(paths["parent_admission"]))
    raw = capture(paths["parent"])
    need(original["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source.v1"
         and original["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES"
         and original["functions"] == original["parent_functions"] == PARENT_FUNCTIONS
         and original["prefix"] == PARENT_PREFIX
         and original["source"] == identity(raw) and original["source_sha256"] == identity(raw)["sha256"]
         and original["complete_original2440_and_every_ancestor_constructor_reexecuted"]
         and original["complete_original2440_admission_equal_without_omitting_fields"]
         and original["complete_parent_inverse"]
         and original["complete_parent_inverse_identity"] == original["parent"]
         and original["changed_parent_functions"] == ["f32_public_ad_v2_command"]
         and original["added_functions"] == [] and original["unchanged_parent_functions"] == 2439
         and len(original["complete_Owner_import_body_identities"]) == 19
         and original["original_all_getters_and_existing_acquire_and_drop_bodies_unchanged"]
         and original["original_action11_refusal_and_existing_other_domains_unchanged"]
         and original["complete_original_clone_planner_and_Owner10_19_preserved"]
         and original["complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved"]
         and original["all_original_resource_limits_and_numerical_populations_required"]
         and original["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and original["direct_noncontiguous_leaf_implementation_still_missing"]
         and original["no_session_family_selector"]
         and original["source_only"] and not original["native_built"]
         and not original["native_executed"] and not original["actual_Torch_executed"]
         and not original["old_image_evidence_transferred"] and not original["runtime_qualified"],
         "entire actual acquire2440 parent with all original source, Owner and resource obligations")
    reconstructed, repeated = previous.compose(
        *(Path(original["arguments"][name]) for name in previous.ARGUMENTS))
    need(reconstructed == raw and canonical(repeated) == canonical(original),
         "rerun every complete original acquire2440 constructor and compare every admission field")
    for path, fact in original["inputs"].items():
        capture(path, fact)
    candidate, extension = patch.apply(reconstructed, identity(reconstructed))
    need(extension["schema"] == "heptatorch.int32-compare.complete-source.v1"
         and extension["status"] == "PASS_COMPLETE_INT32_COMPARE_PARENT_AND_FUNCTION_INVERSES"
         and extension["functions"] == FUNCTIONS and extension["parent_functions"] == PARENT_FUNCTIONS
         and extension["parent_profile"] == "nestedint32publicadacquire_2440"
         and extension["source"] == identity(candidate) and extension["parent"] == identity(raw)
         and extension["complete_parent_inverse"]
         and extension["changed_functions"] == list(CHANGED)
         and extension["added_functions"] == list(ADDED) and extension["new_opcodes"] == []
         and extension["unchanged_parent_functions"] == PARENT_FUNCTIONS - 1
         and len(extension["whole_original_function_inverses"]) == 4
         and len(extension["complete_original_I64_compare"]) == 12
         and len(extension["complete_existing_raw_layout_and_constructor_bodies"]) == 7
         and len(extension["original_fixed_helper_identities"]) == 19
         and extension["entire_private_views_inverse"]["complete_original_function_inverse"]
         and extension["old_I64_math_and_Bool_layout_bodies_unchanged"]
         and extension["original_header_handle_publication_and_error_predicates_retained"]
         and extension["input_and_output_ownership_policies_unchanged"]
         and extension["same_dtype_no_gradient_only"]
         and extension["opcode"] == 153 and extension["version"] == 1
         and extension["input_dtype_id"] == 7 and extension["input_dtype_width"] == 4
         and extension["output_dtype_id"] == 1 and extension["output_dtype_width"] == 1
         and extension["geometry_width"] == 8
         and extension["full_parent_reconstruction_required_by_caller"]
         and not extension["parent_reconstructed_by_this_patch"]
         and extension["source_only"] and not extension["native_executed"]
         and not extension["actual_Torch_executed"] and not extension["runtime_qualified"],
         "entire private signed32-to-Bool layer with complete actual parent and function inverses")
    for path, fact in extension["inputs"].items():
        capture(path, fact)
    ledger = json.loads(capture(CURRENT / "rankn_int32_compare_v1/source-edits.json"))
    *_, primitives, ssa, calls = previous.modules(capture)
    before, after = (primitives.functions(source) for source in (raw, candidate))
    need(len(before) == PARENT_FUNCTIONS and len(after) == FUNCTIONS
         and HEADER + b"".join(before.values()) == raw and HEADER + b"".join(after.values()) == candidate
         and list(after) == [*before, *ADDED]
         and {name for name in before if before[name] != after[name]} == set(CHANGED),
         "all receiving bytes and original function order; one changed body and exactly four additions")
    restored = {name: after[name] for name in before}
    for name in CHANGED:
        row = ledger["whole_original_derivations"][name]
        body = after[name]
        need(identity(body) == row["derived"], "whole changed command identity")
        for edit in reversed(row["edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(type(edit["count"]) is int and edit["count"] == 1 and body.count(new) == 1,
                 "one exact original tensor-callee inverse")
            body = body.replace(new, old, 1)
        need(body == before[name] and identity(body) == row["original"],
             "entire original command and original comparison header restored")
        restored[name] = body
    inverse = HEADER + b"".join(restored.values())
    need(inverse == raw, "every complete original acquire2440 source byte restored")
    retained = {}
    for name in original["retained_complete_native_roots"]:
        if name in CHANGED:
            continue
        need(after[name] == before[name],
             "whole prior typed, clone, layout, arithmetic, reduction, acquisition or release root")
        retained[name] = identity(after[name])
    imported = {}
    for name, fact in original["complete_Owner_import_body_identities"].items():
        need(after[name] == before[name] and identity(after[name]) == fact,
             "all nineteen actual compiled Owner import bodies unchanged")
        imported[name] = fact
    need(len(imported) == 19 and primitives.external(after) == primitives.external(before),
         "complete Owner ABI and all external runtime dependencies unchanged")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all current callable ABI bounds")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    audit = calls.audit(after, calls.functions(rng))
    need(canonical(audit) == canonical(extension["complete_call_audit"]),
         "independent complete native call audit agrees")
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "no session-family dispatch or admission")
    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)
    required = dict(original["required_same_image_tests"])
    required.update(
        complete_original_acquire2440_populations_on_this_successor_required=True,
        original2440_cold_or_numerical_qualification_not_transferred=True,
        complete_original_I64_comparison_inputs=2566,
        complete_original_I64_comparison_action_calls=15396,
        complete_original_I64_comparison_raw_corruption_controls=8,
        complete_original_I64_comparison_resource_limit_bytes=24 << 20,
        complete_original_I64_comparison_allocation_failures=6,
        complete_original_I64_comparison_same_child_recoveries=6,
        full_new_Int32_six_comparisons_and_Bool_layout_same_image_required=True,
        signed32_extrema_full64_geometry_broadcast_empty_alias_Owner_and_release_required=True,
        actual_fresh_private_Torch_and_full_raw_replays_required=True)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every actual complete source input unchanged")
    return candidate, dict(
        schema="heptatorch.nested-options-int32-compare.source.v1",
        status="PASS_COMPLETE2444_INT32_COMPARE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name:str(path) for name, path in paths.items()},
        parent_functions=PARENT_FUNCTIONS, parent=identity(raw),
        complete_original_acquire2440_source_admission=original,
        complete_int32_comparison_source_admission=extension,
        complete_original2440_and_every_ancestor_constructor_reexecuted=True,
        complete_original2440_admission_equal_without_omitting_fields=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - 1,
        whole_original_function_inverses=extension["whole_original_function_inverses"],
        retained_complete_native_roots=retained,
        complete_Owner_import_body_identities=imported,
        complete_native_call_audit=audit, complete_static_preflight=static,
        complete_actual_outer_dispatch_closure=extension["complete_outer_dispatch_closure"],
        original_I64_comparison_math_and_Bool_layout_bodies_unchanged=True,
        original_all_getters_and_existing_acquire_and_drop_bodies_unchanged=True,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved=True,
        direct_noncontiguous_leaf_implementation_still_missing=True,
        all_original_resource_limits_and_numerical_populations_required=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_comparison_resource_limit_bytes=24 << 20,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family, selector_offset_functions=selectors),
        native_comparison_contract={key:ledger[key] for key in
            ("opcode", "version", "actions", "input_dtype_id", "input_dtype_width",
             "output_dtype_id", "output_dtype_width", "geometry_width", "word_maximum",
             "maximum_rank", "maximum_nonempty_output_elements", "same_dtype_only")},
        required_same_image_tests=required, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    need(__debug__, "complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args, name) is None for name in (*ARGUMENTS, "output")),
             "static preflight has no runtime input")
        proof = check_sources()
        print(json.dumps({key:proof[key] for key in ("status", "functions", "parent_functions")},
                         sort_keys=True))
        return
    need(all(getattr(args, name) is not None for name in (*ARGUMENTS, "output")),
         "complete receiving source, full admission and fresh output required")
    source, proof = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "whole emitted source byte readback")
    print(json.dumps({key:proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
