#!/usr/bin/env python3
"""Reconstruct the full2468 union, remove only two proved dead blocks, and retain all complete parent inverses."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
ROOT = CURRENT.parents[1]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2468
PARENT_FUNCTIONS = 2465
BITWISE_FUNCTIONS = 2443
COMMON_FUNCTIONS = 2440
PREFIX = "hianestedint32publicaddirectlayoutcomparebitwise"
ARGUMENTS = ("parent", "parent_admission", "bitwise_parent", "bitwise_admission")
CHANGED = ("rankn_i64_bitwise_command", "tdl60011_contains", "tdl60011_descriptor_valid")
ADDED = ("rankn_int32_bitwise_fill", "rankn_int32_bitwise_tensor", "rankn_int32_bitwise_dispatch")
CFG_CHANGED = ("tdl60011_contains", "tdl60011_descriptor_valid")
MODULES = {
    "nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py":
        dict(bytes=38888, sha256="05e6318b9960a988c0b32d680157bdb95f5e279ff4222b3b0feb5e99253a9b14"),
    "typed_triangle60011_direct_cfg_v1/patch.py":
        dict(bytes=15950, sha256="6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21"),
    "typed_triangle60011_direct_cfg_v1/changes.hepta":
        dict(bytes=2140, sha256="11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b"),
    "typed_triangle60011_direct_cfg_v1/source-edits.json":
        dict(bytes=7653, sha256="550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92"),
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2468 union with exact CFG correction: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "whole ordinary single-link source")
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before,k) == getattr(after,k) for k in fields),
         "every source byte remains stable during complete reading")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "complete imported source unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[k] == v for k,v in expected.items()),
             "complete fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "same complete source on repeated reads")
        return raw
    return inputs, capture


def components(capture):
    for relative, fact in MODULES.items():
        capture(CURRENT / relative, fact)
    base = load(CURRENT / "nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py",
                "cfg2468_complete_unchanged_union_constructor")
    cfg = load(CURRENT / "typed_triangle60011_direct_cfg_v1/patch.py", "cfg2468_exact_two_complete_body_inverses")
    need(base.FUNCTIONS == FUNCTIONS and base.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and base.BITWISE_FUNCTIONS == BITWISE_FUNCTIONS and base.COMMON_FUNCTIONS == COMMON_FUNCTIONS
         and base.ARGUMENTS == ARGUMENTS and base.PREFIX == PREFIX and base.HEADER == cfg.HEADER == HEADER
         and tuple(cfg.CHANGED) == CFG_CHANGED and tuple(base.CHANGED) == (CHANGED[0],)
         and tuple(base.ADDED) == ADDED and not set(CFG_CHANGED).intersection(base.CHANGED + base.ADDED),
         "entire unchanged2468 composition and disjoint exact two-body structural successor")
    return base, cfg


def modules(capture):
    base, _ = components(capture)
    return base.modules(capture)


def capture_proof(capture, proof, key):
    for path, fact in proof[key].items():
        capture(path, fact)


def check_sources():
    inputs, capture = capturing()
    base, cfg = components(capture)
    previous, structural = base.check_sources(), cfg.check_sources()
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source-controls.v1"
         and previous["status"] == "PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_CONTROLS"
         and previous["functions"] == FUNCTIONS and previous["parent_functions"] == PARENT_FUNCTIONS
         and previous["bitwise_functions"] == BITWISE_FUNCTIONS and previous["common_functions"] == COMMON_FUNCTIONS
         and previous["disjoint_nine_plus_one_plus_one_changes_and_twenty_one_plus_four_plus_three_additions"]
         and previous["strict_fixed2440_bitwise_patch_unmodified"]
         and previous["complete_parent_bitwise_and_common_inverses_still_required"]
         and previous["direct_only_noncontiguous_raw16_leaf_scope_preserved"]
         and previous["new_public_noncontiguous_view_domain_not_enabled"]
         and previous["complete_original_clone_and_Owner10_19_policies_preserved"]
         and previous["original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_preserved"]
         and previous["all_original_and_new_same_image_populations_required"],
         "every complete original union source control, domain boundary and resource obligation")
    need(structural["status"] == "PASS_COMPLETE_DIRECT_CFG_SOURCE_AND_ORIGINAL30_INVERSES"
         and structural["changed_functions"] == list(CFG_CHANGED) and structural["added_functions"] == []
         and len(structural["original30_CFG"]) == len(structural["current30_CFG"]) == 30
         and all(not row["unreachable"] for row in structural["current30_CFG"].values())
         and all(row["full_original_inverse"] and row["full_reachable_bytes_unchanged"]
                 for row in structural["complete_function_inverses"].values())
         and len(structural["complete_function_inverses"]) == 2,
         "full original9 plus21 function inverses and exactly two dead-tail deletions")
    capture_proof(capture, previous, "inputs")
    capture_proof(capture, structural, "complete_inputs")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source remains unchanged after all controls")
    return dict(schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source-controls.v2",
        status="PASS_COMPLETE2468_BITWISE_CFG_SOURCE_CONTROLS", functions=FUNCTIONS,
        parent_functions=PARENT_FUNCTIONS, bitwise_functions=BITWISE_FUNCTIONS, common_functions=COMMON_FUNCTIONS,
        complete_intermediate2468_source_controls=previous, complete_CFG_source_controls=structural,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        all_original_source_control_bodies_and_fixed_parents_unmodified=True,
        complete_regenerated2465_2443_2440_inverses_and_intermediate2468_inverse_required=True,
        corrected2465_source_reconstructed_for_independent_commuting_inverse_required=True,
        complete_final2468_CFG_required=True, current_numerical_and_resource_contracts_unchanged=True,
        original_actual_compiler_AB_is_unit_only_and_does_not_qualify_this_image=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission, bitwise_parent, bitwise_admission):
    paths = {name:Path(value).resolve(strict=True)
             for name,value in zip(ARGUMENTS, (parent, parent_admission, bitwise_parent, bitwise_admission))}
    inputs, capture = capturing()
    base, cfg = components(capture)
    parent_raw, side_raw = capture(paths["parent"]), capture(paths["bitwise_parent"])
    parent_proof, side_proof = json.loads(capture(paths["parent_admission"])), json.loads(capture(paths["bitwise_admission"]))
    intermediate, previous = base.compose(*(paths[name] for name in ARGUMENTS))
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source.v1"
         and previous["status"] == "PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_INVERSES"
         and previous["source"] == identity(intermediate) and previous["functions"] == FUNCTIONS
         and previous["parent"] == identity(parent_raw) and previous["bitwise_parent"] == identity(side_raw)
         and canonical(previous["complete_original2465_source_admission"]) == canonical(parent_proof)
         and canonical(previous["complete_original2443_bitwise_source_admission"]) == canonical(side_proof)
         and previous["complete_parent_inverse"] and previous["complete_bitwise_parent_inverse"]
         and previous["complete_common_parent_inverse"] and previous["complete_common_inverse_through_each_parent"]
         and previous["complete_original2465_and_all_ancestor_constructors_reexecuted"]
         and previous["complete_original_admissions_equal_without_omitting_fields"],
         "every complete old2468 intermediate byte and all original parent admissions are regenerated first")
    capture_proof(capture, previous, "inputs")
    candidate, correction = cfg.apply(intermediate, identity(intermediate), FUNCTIONS)
    corrected_parent, parent_correction = cfg.apply(parent_raw, identity(parent_raw), PARENT_FUNCTIONS)
    capture_proof(capture, correction, "complete_inputs")
    capture_proof(capture, parent_correction, "complete_inputs")
    need(correction["changed_parent_functions"] == parent_correction["changed_parent_functions"] == list(CFG_CHANGED)
         and correction["added_functions"] == parent_correction["added_functions"] == []
         and correction["complete_parent_inverse_identity"] == identity(intermediate)
         and parent_correction["complete_parent_inverse_identity"] == identity(parent_raw)
         and correction["every_current_block_reachable"] and parent_correction["every_current_block_reachable"]
         and correction["entire_call_graph_unchanged"] and parent_correction["entire_call_graph_unchanged"]
         and correction["all_reachable_instruction_bytes_and_callable_ABIs_unchanged"]
         and parent_correction["all_reachable_instruction_bytes_and_callable_ABIs_unchanged"],
         "exact same two dead-tail deletions independently applied to the complete2468 and complete2465 sources")
    parent_constructor, common_constructor, bitwise_patch = base.layers(capture)
    common_admission = previous["complete_original_acquire2440_source_admission"]
    common_raw, common_repeated = common_constructor.compose(
        *(Path(common_admission["arguments"][name]) for name in common_constructor.ARGUMENTS))
    need(identity(common_raw) == previous["common_parent"]
         and canonical(common_repeated) == canonical(common_admission),
         "whole common2440 source and every admission field reconstructed independently again")
    capture_proof(capture, common_repeated, "inputs")
    *_, parser, ssa, calls = common_constructor.modules(capture)
    before, after, original_parent, corrected_parent_functions, side, common = (
        parser.functions(raw) for raw in
        (intermediate, candidate, parent_raw, corrected_parent, side_raw, common_raw))
    parent_changes = tuple(parent_constructor.PARENT_CHANGED + parent_constructor.CHANGED)
    parent_additions = tuple(parent_constructor.PARENT_ADDED + parent_constructor.ADDED)
    need(len(before) == len(after) == FUNCTIONS and len(original_parent) == len(corrected_parent_functions) == PARENT_FUNCTIONS
         and len(side) == BITWISE_FUNCTIONS and len(common) == COMMON_FUNCTIONS
         and list(after) == list(original_parent) + list(ADDED)
         and list(original_parent) == list(common) + list(parent_additions)
         and list(side) == list(common) + list(ADDED)
         and set(CFG_CHANGED).issubset(parent_additions)
         and not set(CFG_CHANGED).intersection(common)
         and not set(CFG_CHANGED).intersection(side),
         "whole ordered rosters and both corrected helpers are complete direct-layout additions")
    for raw, functions in ((intermediate,before), (candidate,after), (parent_raw,original_parent),
                           (corrected_parent,corrected_parent_functions), (side_raw,side), (common_raw,common)):
        need(HEADER + b"".join(functions.values()) == raw, "all complete ordered source bytes accounted for")


    inverse_intermediate = {name:before[name] if name in CFG_CHANGED else body for name,body in after.items()}
    need(HEADER + b"".join(inverse_intermediate.values()) == intermediate
         and {name for name in before if before[name] != after[name]} == set(CFG_CHANGED),
         "the full original2468 intermediate including both invalid original blocks is recovered")
    inverse_corrected_parent = dict(after)
    inverse_corrected_parent[base.CHANGED[0]] = original_parent[base.CHANGED[0]]
    for name in ADDED:
        del inverse_corrected_parent[name]
    need(HEADER + b"".join(inverse_corrected_parent.values()) == corrected_parent,
         "removing the bitwise delta from final2468 exactly equals independently corrected2465")
    inverse_parent = dict(inverse_corrected_parent)
    for name in CFG_CHANGED:
        inverse_parent[name] = original_parent[name]
    need(HEADER + b"".join(inverse_parent.values()) == parent_raw,
         "whole original2465 source restored after both structural corrections and bitwise delta")
    inverse_side = dict(after)
    for name in parent_changes:
        inverse_side[name] = side[name]
    for name in parent_additions:
        del inverse_side[name]
    need(HEADER + b"".join(inverse_side.values()) == side_raw,
         "the complete strict2443 bitwise source is recovered including every original ordered byte")
    inverse_common = dict(after)
    for name in parent_changes + tuple(base.CHANGED):
        inverse_common[name] = common[name]
    for name in parent_additions + ADDED:
        del inverse_common[name]
    need(HEADER + b"".join(inverse_common.values()) == common_raw,
         "all fixed2440 bytes recovered from the final source without a flexible parent contract")
    need({name for name in original_parent if original_parent[name] != after[name]} == set(CHANGED)
         and sum(original_parent[name] == after[name] for name in original_parent) == 2462
         and {name for name in side if side[name] != after[name]} == set(parent_changes)
         and sum(side[name] == after[name] for name in side) == 2433
         and {name for name in common if common[name] != after[name]} == set(parent_changes + tuple(base.CHANGED))
         and sum(common[name] == after[name] for name in common) == 2429,
         "final actual three/ten/eleven changed-parent populations and complete unchanged-body counts")
    sibling_arguments = parent_proof["arguments"]
    direct_raw = capture(Path(sibling_arguments["parent"]))
    compare_raw = capture(Path(sibling_arguments["comparison_parent"]))
    direct, compare = parser.functions(direct_raw), parser.functions(compare_raw)
    direct_changes = tuple(parent_constructor.CHANGED) + tuple(base.CHANGED) + CFG_CHANGED
    direct_additions = tuple(parent_constructor.ADDED) + ADDED
    compare_changes = tuple(parent_constructor.PARENT_CHANGED) + tuple(base.CHANGED)
    compare_additions = tuple(parent_constructor.PARENT_ADDED) + ADDED
    need(identity(direct_raw) == parent_proof["parent"] and identity(compare_raw) == parent_proof["comparison_parent"]
         and len(direct) == 2461 and len(compare) == 2444
         and HEADER + b"".join(direct.values()) == direct_raw
         and HEADER + b"".join(compare.values()) == compare_raw
         and {name for name in direct if direct[name] != after[name]} == set(direct_changes)
         and {name for name in compare if compare[name] != after[name]} == set(compare_changes)
         and len(direct_changes) == 4 and len(direct_additions) == 7
         and len(compare_changes) == 10 and len(compare_additions) == 24
         and sum(direct[name] == after[name] for name in direct) == 2457
         and sum(compare[name] == after[name] for name in compare) == 2434,
         "whole actual direct2461 and comparison2444 source identities and complete final body census")
    for old_raw, old_functions, changed_names, added_names in (
        (direct_raw, direct, direct_changes, direct_additions),
        (compare_raw, compare, compare_changes, compare_additions)):
        restored = dict(after)
        for name in changed_names:
            restored[name] = old_functions[name]
        for name in added_names:
            del restored[name]
        need(HEADER + b"".join(restored.values()) == old_raw,
             "every full direct2461/comparison2444 byte recovered through the structural and union deltas")
    current_CFG = {name:cfg.cfg(body) for name,body in after.items()}
    need(len(current_CFG) == FUNCTIONS and all(not row["unreachable"] for row in current_CFG.values())
         and canonical(current_CFG) == canonical(correction["current_full_source_CFG"])
         and parser.external(after) == parser.external(before)
         and {name:parser.direct(body) for name,body in after.items()} ==
             {name:parser.direct(body) for name,body in before.items()},
         "every final block reachable, with exactly the same whole native call graph and external dependencies")
    retained, dispositions = {}, {}
    for name, fact in previous["retained_complete_native_roots"].items():
        need(identity(before[name]) == fact, "entire intermediate recorded policy body")
        if name in CFG_CHANGED:
            dispositions[name] = correction["complete_function_inverses"][name]
            need(dispositions[name]["before"] == fact and dispositions[name]["after"] == identity(after[name]),
                 "only the explicit dead-block inverse qualifies a changed recorded helper")
        else:
            need(after[name] == before[name], "whole recorded native policy body preserved: " + name)
            retained[name] = fact
    need(canonical(correction["complete_Owner_support"]["definitions"]) ==
             canonical(previous["complete_Owner_support"]["definitions"])
         and canonical(correction["complete_Owner_support"]["aggregate_imports"]) ==
             canonical(previous["complete_Owner_support"]["aggregate_imports"])
         and len(correction["complete_Owner_support"]["definitions"]) == 10
         and len(correction["complete_Owner_support"]["aggregate_imports"]) == 19,
         "all10 complete Owner bodies and19 actual aggregate imports remain identical")
    required = dict(previous["required_same_image_tests"])
    need(required == previous["required_same_image_tests"]
         and required["complete_original2465_and_new_Int32_bitwise_populations_on_one2468_image_required"]
         and required["original_bitwise56MiB3_allocation_failures3_same_child_recoveries_required"],
         "all entire original same-image test obligations retained")
    required.update(complete2468_CFG_corrected_two_cold_builds_required=True,
        complete_original4944_resource12_and906_resource12_on_current_image_required=True,
        complete_current_direct_layout_IEEE_population_on_same_image_required=True,
        complete_comparison_and_bitwise_populations_on_current_image_required=True,
        compiler_unit_AB_pass_does_not_qualify_current_whole_image=True)
    static = check_sources()
    capture_proof(capture, static, "inputs")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source and admission inputs stable after final inverse")


    return candidate, dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source.v2",
        status="PASS_COMPLETE2468_BITWISE_CFG_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        arguments={name:str(path) for name,path in paths.items()},
        parent_functions=PARENT_FUNCTIONS, parent=identity(parent_raw),
        bitwise_functions=BITWISE_FUNCTIONS, bitwise_parent=identity(side_raw),
        common_functions=COMMON_FUNCTIONS, common_parent=identity(common_raw),
        intermediate_functions=FUNCTIONS, intermediate=identity(intermediate),
        complete_intermediate2468_source_admission=previous,
        complete_original2465_source_admission=parent_proof,
        complete_original2443_bitwise_source_admission=side_proof,
        complete_original_acquire2440_source_admission=common_admission,
        complete_CFG_source_admission=correction,
        complete_corrected2465_CFG_source_admission=parent_correction,
        corrected2465_source=identity(corrected_parent),
        complete_original2465_2443_2440_and_intermediate2468_sources_reexecuted=True,
        complete_original_admission_objects_preserved_without_omitting_fields=True,
        complete_intermediate_inverse=True, complete_intermediate_inverse_identity=identity(intermediate),
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(parent_raw),
        complete_bitwise_parent_inverse=True, complete_bitwise_parent_inverse_identity=identity(side_raw),
        complete_common_parent_inverse=True, complete_common_parent_inverse_identity=identity(common_raw),
        complete_corrected2465_inverse=True, complete_corrected2465_inverse_identity=identity(corrected_parent),
        complete_direct2461_inverse=True, complete_direct2461_inverse_identity=identity(direct_raw),
        complete_compare2444_inverse=True, complete_compare2444_inverse_identity=identity(compare_raw),
        complete_CFG_and_bitwise_transformations_commute_on_the_whole_parent=True,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED), unchanged_parent_functions=2462,
        changed_bitwise_parent_functions=list(parent_changes), added_bitwise_parent_functions=list(parent_additions),
        unchanged_bitwise_parent_functions=2433,
        changed_common_functions=list(parent_changes + tuple(base.CHANGED)),
        added_common_functions=list(parent_additions + ADDED), unchanged_common_functions=2429,
        changed_intermediate_functions=list(CFG_CHANGED), added_intermediate_functions=[],
        unchanged_intermediate_functions=2466,
        current_direct2461_changed_functions=4, current_direct2461_added_functions=7,
        current_direct2461_unchanged_functions=2457,
        current_compare2444_changed_functions=10, current_compare2444_added_functions=24,
        current_compare2444_unchanged_functions=2434,
        retained_complete_native_roots=retained, complete_CFG_recorded_root_dispositions=dispositions,
        complete_Owner_support=correction["complete_Owner_support"],
        complete_Owner_import_body_identities=correction["complete_Owner_support"]["aggregate_imports"],
        complete_native_call_audit=correction["complete_native_call_audit"],
        complete_current_call_closures=previous["complete_current_call_closures"],
        complete_actual_outer_dispatch_closure=previous["complete_actual_outer_dispatch_closure"],
        complete_current_CFG=current_CFG,
        entire_actual_source_CFG_checked=True, all2468_functions_have_only_reachable_blocks=True,
        all_reachable_instruction_bytes_and_callable_ABIs_unchanged=True,
        entire_native_call_graph_unchanged=True, only_two_unreachable_terminal_blocks_removed=True,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        full_original_I64_bitwise_and_comparison_math_and_layout_bodies_preserved=True,
        original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_unchanged=True,
        new_noncontiguous_direct_leaf_source_present=True, new_noncontiguous_public_user_view_source_present=False,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        original_optimizer_noncontiguous_parameter_domain_not_extended=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_comparison_resource_limit_bytes=24 << 20, original_bitwise_resource_limit_bytes=56 << 20,
        complete_original_same_image_requirements=previous["required_same_image_tests"],
        required_same_image_tests=required, complete_static_preflight=static,
        no_session_family_selector=True, selector_census=previous["selector_census"],
        original_failed2461_image_reclassified=False,
        exact_compiler_unit_AB_does_not_transfer_whole_image_qualification=True,
        dense_bound_operand_layout_IEEE_correction_not_in_this_image=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, old_image_evidence_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args,name) is None for name in (*ARGUMENTS,"output")), "source preflight has no native input")
        proof = check_sources()
        print(json.dumps({key:proof[key] for key in ("status","functions","parent_functions","bitwise_functions")}, sort_keys=True))
        return
    need(all(getattr(args,name) is not None for name in (*ARGUMENTS,"output")),
         "complete original2465 and2443 sources with their entire admissions and a fresh output")
    candidate, proof = compose(*(getattr(args,name) for name in ARGUMENTS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "source-admission.json").write_text(json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == candidate, "whole final corrected source read back")
    print(json.dumps({key:proof[key] for key in ("status","functions","source")}, sort_keys=True))


if __name__ == "__main__":
    main()
