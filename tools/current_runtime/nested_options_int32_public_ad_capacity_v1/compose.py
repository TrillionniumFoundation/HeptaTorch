#!/usr/bin/env python3
"""Preserve complete2409 and replace only the original contiguous-tail capacity planner."""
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
FUNCTIONS = 2409
PARENT_FUNCTIONS = 2409
PREFIX = "hianestedint32publicadcapacity"
ARGUMENTS = ("parent", "parent_admission")
MODULES = {
    "nested_options_int32_public_ad_v1/compose.py": "d8ef6b23d264090e3fe534422b4e50ce15c8f3f188c75b615f12907536ee5596",
    "nested_options_triangle_capacity_v1/compose.py": "6d8f389a6ad8bd0e9ce207ae148714caec9a693a719966d05adbabc9e1de9b67",
    "extent_tail_growth_v1/patch.py": "30ae99ed3cb07cf73f43a99f2aa4f50c3f95bbee8702032a54f2e624c2bbdf19",
    "extent_tail_growth_v1/storage_capacity.hepta": "bb824fea8e66e3e5182cd80a01642d7e68d6b9d0994718dbbb2db3a98030b662",
    "extent_tail_growth_v1/body-edit.json": "d117b0b41da82d38bd7c2547a44d98df915ea37105f0e2a810de3e5898c8f0a5",
    "extent_tail_growth_v1/README.md": "e2a7e71646eee35300020b02901cd548ce86168193caaf62f1af221a8ff1366e",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2409 capacity source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "whole input stable throughout complete read")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "complete imported producer unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed source or admission: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated whole inputs unchanged")
        return raw
    return inputs, capture


def modules(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    recipient = load(CURRENT / "nested_options_int32_public_ad_v1/compose.py",
                     "capacity2409_complete_public_ad_and_Int32_parent")
    original_capacity = load(CURRENT / "nested_options_triangle_capacity_v1/compose.py",
                             "capacity2409_complete_existing_Owner_unit_admission")
    patch = load(CURRENT / "extent_tail_growth_v1/patch.py", "capacity2409_exact_original_patch")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "capacity2409_complete_native_reader")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "capacity2409_complete_SSA_reader")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "capacity2409_complete_call_reader")
    need(recipient.FUNCTIONS == PARENT_FUNCTIONS and recipient.PARENT_FUNCTIONS == 2405
         and recipient.DONOR_FUNCTIONS == 2388 and recipient.COMMON_FUNCTIONS == 2384
         and recipient.PREFIX == "hianestedint32publicad"
         and recipient.ARGUMENTS == ("parent", "parent_admission", "ad_parent", "ad_admission")
         and tuple(recipient.ADDED) == (
             "f32_public_ad_v2_select", "f32_public_ad_v2_command",
             "f32_public_ad_v2_emit_response", "f32_public_ad_v2_previous_command")
         and original_capacity.FUNCTIONS == original_capacity.PARENT_FUNCTIONS == 2366
         and original_capacity.HEADER == HEADER,
         "exact complete2409 constructor and original separately linked Owner support admission")
    return recipient, original_capacity, patch, primitives, parser, calls


def check_sources():
    inputs, capture = capturing()
    recipient, original_capacity, patch, primitives, parser, calls = modules(capture)
    parent_static = recipient.check_sources()
    need(parent_static["status"] == "PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_CONTROLS"
         and parent_static["functions"] == PARENT_FUNCTIONS
         and parent_static["parent_functions"] == 2405
         and parent_static["donor_functions"] == 2388
         and parent_static["common_functions"] == 2384
         and parent_static["original_F32_source_controls"] == 12
         and parent_static["original_Int32_retained_view_source_controls"] == 14
         and parent_static["original_F32_native_fragments_unchanged"]
         and parent_static["original_Int32_native_fragments_unchanged"]
         and parent_static["full_both_parent_reconstruction_required"]
         and not parent_static["native_executed"] and not parent_static["runtime_qualified"],
         "all complete original2409 sibling source controls retained")
    for path, fact in parent_static["inputs"].items():
        capture(path, fact)
    original, replacement, policies, static = patch.source_check()
    need(static["status"] == "PASS_COMPLETE_EXTENT_TAIL_SOURCE_INVERSE"
         and static["changed_function"] == "storage_capacity"
         and static["functions_added"] == 0 and static["literal_source_edits"] == 1
         and static["complete_function_inverse"] and len(policies) == 11
         and len(static["preserved_policy_functions"]) == 10
         and tuple(primitives.functions(original)) == tuple(primitives.functions(replacement)) ==
             ("storage_capacity",)
         and identity(replacement) == dict(bytes=5720,
             sha256="bb824fea8e66e3e5182cd80a01642d7e68d6b9d0994718dbbb2db3a98030b662"),
         "the entire unchanged original capacity patch and every preserved pool/layout policy")
    for relative, fact in static["complete_inputs"].items():
        capture(ROOT / relative, fact)
    parser.check_ssa("storage_capacity", original)
    parser.check_ssa("storage_capacity", replacement)
    owner_raw, owners, owner_proof, portable = original_capacity.owner_support(capture)
    need(len(owners["definitions"]) == 10 and len(owners["imports"]) == 19
         and owner_proof["complete_original_owner_unit_unchanged"]
         and owner_proof["actual_transaction_route"] == ["step", "tensor_step", "step_impl", "entry"]
         and owner_proof["complete_trial_constructor_route"] ==
             ["step_impl", "make_trial", "clone_state"]
         and owner_proof["owner_unit_not_part_of_aggregate_function_count"],
         "all original ten Owner bodies, nineteen imports and complete clone/commit routes")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete static input unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-capacity.source-controls.v1",
        status="PASS_COMPLETE2409_CAPACITY_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        changed_function="storage_capacity", functions_added=0,
        complete_original2409_source_controls=parent_static,
        complete_capacity_static_proof=static,
        complete_separately_compiled_owner_support=owner_proof,
        original_F32_source_controls=12, original_Int32_retained_view_source_controls=14,
        original_one_function_source_inverse=True, complete_pool_policy_count=10,
        complete_owner_function_count=10, complete_owner_import_count=19,
        original_capacity_source_controls_still_required=6,
        entire_parent_reconstruction_still_required=True, inputs=inputs,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        original2366_capacity_numerical_qualification_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    recipient, original_capacity, patch, primitives, parser, calls = modules(capture)
    parent_raw = capture(paths["parent"])
    parent_admission_raw = capture(paths["parent_admission"])
    parent_proof = json.loads(parent_admission_raw)
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-public-ad.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedint32publicad"
         and parent_proof["source"] == identity(parent_raw)
         and parent_proof["source_sha256"] == identity(parent_raw)["sha256"]
         and parent_proof["parent_functions"] == 2405
         and parent_proof["donor_functions"] == 2388
         and parent_proof["common_functions"] == 2384
         and parent_proof["complete_parent_inverse"]
         and parent_proof["complete_original_F32_donor_inverse"]
         and parent_proof["complete_common_source_and_admission_bytes_equal"]
         and parent_proof["complete_both_parent_sources_and_all_ancestor_admissions_reexecuted"]
         and parent_proof["complete_60016_and_all_prior_dispatch_routes_retained"]
         and parent_proof["complete_true_Int32_expand_and_mixed_target_source_routes_retained"]
         and parent_proof["complete_original_F32_graph_root_Storage_Version_release_and_I64_bodies_unchanged"]
         and parent_proof["no_session_family_selector"]
         and not parent_proof["runtime_qualified"],
         "the exact complete2409 source with both original siblings and all ancestor admissions")
    rebuilt, regenerated = recipient.compose(
        *(Path(parent_proof["arguments"][name]) for name in recipient.ARGUMENTS))
    need(rebuilt == parent_raw and canonical(regenerated) == canonical(parent_proof),
         "all2409 source bytes and every complete parent/donor admission field reexecuted")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)
    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)

    candidate, capacity = patch.apply(parent_raw, PARENT_FUNCTIONS, identity(parent_raw)["sha256"])
    before, after = primitives.functions(parent_raw), primitives.functions(candidate)
    need(len(before) == len(after) == FUNCTIONS and tuple(before) == tuple(after)
         and HEADER + b"".join(before.values()) == parent_raw
         and HEADER + b"".join(after.values()) == candidate,
         "all2409 complete function names/order and source bytes remain admitted")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["storage_capacity"]
         and capacity["status"] == "PASS_COMPLETE_EXTENT_TAIL_GROWTH_SOURCE_INVERSE"
         and capacity["added_functions"] == []
         and capacity["unchanged_functions"] == 2408
         and capacity["parent"] == identity(parent_raw)
         and capacity["source"] == identity(candidate)
         and capacity["complete_receiving_source_inverse"]
         and capacity["all_other_complete_function_bodies_unchanged"]
         and capacity["source_proof"] == static["complete_capacity_static_proof"],
         "only the entire original capacity planner changes; all2408 other bodies remain exact")
    original, replacement, policies, capacity_static = patch.source_check()
    need(before["storage_capacity"] == original and after["storage_capacity"] == replacement
         and candidate.count(replacement) == 1
         and candidate.replace(replacement, original, 1) == parent_raw
         and capacity_static == static["complete_capacity_static_proof"],
         "complete2409 capacity-to-original2409 byte inverse and identical original single-function patch")
    need(len(policies) == 11
         and all(before[name] == body for name, body in policies.items())
         and all(after[name] == body for name, body in policies.items() if name != "storage_capacity"),
         "every complete original pool, extent, clone, layout, migration and release policy")
    owner_raw, owners, owner_proof, portable = original_capacity.owner_support(capture)
    need(owner_proof == static["complete_separately_compiled_owner_support"]
         and not set(owners["definitions"]).intersection(before)
         and not set(owners["definitions"]).intersection(after),
         "all actual Owner bodies remain in the unchanged separately compiled production unit")
    parent_signatures = portable.parse_source(parent_raw)["signatures"]
    current_signatures = portable.parse_source(candidate)["signatures"]
    need(len(owners["imports"]) == 19, "complete original Owner import census")
    imported_bodies = {}
    for name, signature in owners["imports"].items():
        need(name in before and name in after
             and parent_signatures[name] == signature == current_signatures[name]
             and before[name] == after[name],
             "entire unchanged Owner import ABI/body: " + name)
        imported_bodies[name] = identity(after[name])
    retained_names = tuple(dict.fromkeys((
        "command", "entry", "clone_state", "so_state_migrate", "so_extent_release",
        "alloc", "object_size", "rankn_triangle60010_command", "rankn_expand225_command",
        "to_view_root_retain", "to_view_base_node", "to_view_base_release",
        "rankn_views_base_private", "tmv_previous_views_base_private", *recipient.ADDED)))
    retained = {}
    for name in retained_names:
        need(name in before and name in after and before[name] == after[name],
             "entire current numerical, graph, true-view or Owner root: " + name)
        retained[name] = identity(after[name])
    need(capture(CURRENT / original_capacity.OWNER_UNIT,
                 dict(sha256=original_capacity.MODULES[original_capacity.OWNER_UNIT])) == owner_raw,
         "complete production Owner unit unchanged after current source reconstruction")
    need(primitives.external(before) == primitives.external(after),
         "no new numerical, allocator or host external dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16,
             "all2409 complete native callable parameter bounds")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    call_audit = calls.audit(after, calls.functions(rng))
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors,
         "all2409 functions retain the current per-node graph policies")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete constructor input unchanged")
    required = dict(parent_proof["required_same_image_tests"])
    required.update(original_forward_cases=4944,
        original_forward_physical_replay=True, original_resource_sessions=12,
        original_address_limit_bytes=20 << 20, original_actual_allocation_failures=36,
        original_same_process_recoveries=12, original_count_control=True,
        original_autograd_refusals=24, original_complete_owner_replays=True,
        new_Int32_triangle_cases=804, native_true_expand_cases=3997,
        fresh_true_expand_reference_cases=3836, mathematical_expand_cases=161,
        complete_mixed_true225_root_lifecycles=36, additional_mixed_AD_refusals=24,
        every_original2409_same_image_population_remains_required=True)
    report = dict(schema="heptatorch.nested-options-int32-public-ad-capacity.source.v1",
        status="PASS_COMPLETE2409_CAPACITY_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(parent_admission_raw),
        complete_original2409_source_reconstructed=True,
        complete_original2409_admission_reexecuted=True,
        complete_original2405_and_F32_2388_and_common2384_inverses_reexecuted=True,
        complete_original2409_source_admission=parent_proof,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(parent_raw),
        changed_parent_functions=changed, added_functions=[],
        unchanged_parent_functions=2408,
        complete_capacity_patch=capacity, complete_capacity_static_proof=capacity_static,
        complete_static_preflight=static,
        retained_complete_native_roots=retained,
        complete_separately_compiled_owner_support=owner_proof,
        complete_Owner_import_body_identities=imported_bodies,
        complete_call_audit=call_audit,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family,
                            selector_offset_functions=selectors),
        original_capacity_patch_bytes_unchanged=True,
        original_allocation_deallocation_clone_and_Owner_transaction_bodies_unchanged=True,
        original_numerical_VJP_dispatch_root_Storage_Version_and_release_bodies_unchanged=True,
        original_resource_limit_bytes=20 << 20,
        original_resource_comparison_unchanged=True,
        original_failure=patch.ORIGINAL_FAILURE,
        original2366_capacity_numerical_qualification_transferred=False,
        original_failed_run_requalified=False, required_same_image_tests=required,
        inputs=inputs, source_only=True, native_built=False,
        native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "complete candidate native source readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
