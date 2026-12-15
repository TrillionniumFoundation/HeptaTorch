#!/usr/bin/env python3
"""Reproduce complete2400 and add genuine Int32 retained expand views as complete2405."""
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
FUNCTIONS = 2405
PARENT_FUNCTIONS = 2400
PREFIX = "hianestedint32expand"
ARGUMENTS = ("parent", "parent_admission")
MODULES = {
    "nested_options_int32_triangle_reduction_v1/compose.py": "15fe57931dda1e61636c95235dc8505a20d83e61ba63dfa001ec3cca9c676097",
    "rankn_int32_expand_v1/patch.py": "cf012b17e90012abc888716ef2c69f7eec429e49dee2efaf8914797a9e6bb5f0",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete nested Int32 retained expand: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) for key in fields),
         "stable whole source input")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def compose(parent, parent_admission):
    paths = {name: Path(path).resolve(strict=True)
             for name, path in zip(ARGUMENTS, (parent, parent_admission))}
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed source input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact,
             "every repeated complete source input remains unchanged")
        return raw

    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    parent_raw = capture(paths["parent"])
    parent_proof = json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-triangle-reduction.source.v1"
         and parent_proof["status"] ==
             "PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedint32trianglereduction"
         and parent_proof["source"] == identity(parent_raw),
         "one complete2400 training, nested AD, logical, unary, binary, triangle and reduction parent")
    previous = load(CURRENT / "nested_options_int32_triangle_reduction_v1/compose.py",
                    "int32_expand_complete2400_parent")
    reproduced, reproduced_proof = previous.compose(
        *(Path(parent_proof["arguments"][name]) for name in previous.ARGUMENTS))
    need(reproduced == parent_raw and reproduced_proof == parent_proof
         and parent_proof["complete_parent_inverse"]
         and parent_proof["complete_triangle2388_inverse"]
         and parent_proof["complete_reduction2396_inverse"]
         and parent_proof["complete_common2384_inverse"]
         and parent_proof["entire_original2388_and_all_ancestor_admissions_reexecuted"]
         and parent_proof["independent_reduction2396_reconstructed_over_exact_common2384"]
         and parent_proof["all_original_I64_reduction_implementations_and_refusals_unchanged"]
         and parent_proof[
             "original_int32_triangle_binary_unary_AD_training_nested_logical_factory_fill_bodies_unchanged"]
         and parent_proof["no_session_family_selector"],
         "the entire2400 source, both siblings and every ancestor are reexecuted and byte-identical")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)

    patch = load(CURRENT / "rankn_int32_expand_v1/patch.py",
                 "int32_expand_complete_retained_view_patch")
    static = patch.check_sources()
    need(static["status"] == "PASS_COMPLETE_INT32_EXPAND_SOURCE_INVERSES"
         and static["whole_original_function_inverses"] == 5
         and static["whole_original_expand_functions"] == 10
         and static["complete_root_public_release_policies"] == 13
         and static["rejected_source_control_count"] == 14
         and len(set(static["rejected_source_controls"])) == 14
         and static["prior_triangle_source_control_count"] == 8
         and static["complete_prior_triangle_source"]["prior_unary_source_control_count"] == 7
         and static["source_and_target_int32_dispatch"] and static["true_root_retained_view"]
         and static["original_non_int32_source_and_target_tensor_unchanged"]
         and static["original_shape_storage_version_and_root_predicates_unchanged"]
         and static["complete_parent_reconstruction_required"]
         and not static["parent_reconstructed_by_this_patch"]
         and static["source_only"] and not static["native_executed"]
         and not static["actual_Torch_executed"] and not static["runtime_qualified"],
         "all five full inverses, thirteen complete root policies and fourteen altered-source controls")
    momentum = static["complete_existing_momentum_base_gateway"]
    need(momentum["current_name"] == "rankn_views_base_private"
         and momentum["current"] == dict(bytes=1364,
             sha256="cda74561542e2c82b91adedee3d3ba8af6b5834efa9020daf41210b5d5071511")
         and momentum["alias_name"] == "tmv_previous_views_base_private"
         and momentum["alias"] == dict(bytes=3124,
             sha256="d33eb1ec207fda405e9e646333c576571a6f6a09625b0cd5d80fc5233a0a3f4c")
         and momentum["original_gateway_alias_source_identical"]
         and momentum["current_dual_momentum_wrapper_unchanged"]
         and momentum["session_family_guard_removed_by_existing_dual_composer"],
         "entire current dual momentum gateway and complete retained original root alias")
    candidate, patch_proof = patch.apply(parent_raw, PARENT_FUNCTIONS)
    need(patch_proof["status"] == "PASS_COMPLETE_INT32_EXPAND_PARENT_AND_FUNCTION_INVERSES"
         and patch_proof["parent"] == identity(parent_raw)
         and patch_proof["source"] == identity(candidate)
         and patch_proof["parent_functions"] == PARENT_FUNCTIONS
         and patch_proof["functions"] == FUNCTIONS
         and patch_proof["added_functions"] == list(patch.ADDED)
         and patch_proof["changed_functions"] == ["rankn_expand225_command"]
         and patch_proof["unchanged_parent_functions"] == 2399
         and patch_proof["complete_parent_inverse"]
         and patch_proof["real_root_retained_view"]
         and patch_proof["no_storage_alias_substitution"]
         and patch_proof["source_and_target_int32_dispatch"]
         and patch_proof["storage_version_root_incarnation_and_release_policies_unchanged"]
         and patch_proof["original_non_int32_source_and_target_tensor_unchanged"]
         and patch_proof["all_prior_triangle_unary_and_parent_numerical_bodies_unchanged"]
         and patch_proof["complete_existing_momentum_base_gateway"] == momentum,
         "exact five-function retained-view extension with every original root/Owner predicate")
    for receipt in (static, patch_proof):
        for path, fact in receipt["inputs"].items():
            capture(path, fact)

    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_expand_full_parent_inverse")
    before, after = map(primitives.functions, (parent_raw, candidate))
    need(len(before) == PARENT_FUNCTIONS and len(after) == FUNCTIONS
         and tuple(after) == (*before, *patch.ADDED)
         and HEADER + b"".join(before.values()) == parent_raw
         and HEADER + b"".join(after.values()) == candidate
         and {name for name in before if before[name] != after[name]} ==
             {"rankn_expand225_command"},
         "all2400 receiving bodies and every output byte admitted")
    suffix = b"".join(after[name] for name in patch.ADDED)
    need(candidate.endswith(suffix)
         and primitives.once(candidate[:-len(suffix)], after["rankn_expand225_command"],
                             before["rankn_expand225_command"]) == parent_raw,
         "complete2405-to2400 source inverse")
    need(after["command"] == before["command"]
         and after["tmv_previous_views_base_private"] == before["tmv_previous_views_base_private"]
         and all(after[name] == before[name] for name in patch.POLICIES)
         and all(after[name] == before[name] for name in
                 parent_proof["complete_original_I64_reduction_functions"]),
         "outer routes, all root policies and every old I64 reduction body remain exact")
    families = {name: sorted(set(primitives.direct(body)) & {"ua_family","tosgd_family"})
                for name, body in after.items()
                if set(primitives.direct(body)) & {"ua_family","tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not families and not selectors
         and not any(name.startswith(("ua_","ua2019_","ua2071_","ua2077_")) for name in after),
         "all2405 functions retain per-node routing without a session-family selector")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source input unchanged")
    required = dict(parent_proof["required_same_image_tests"])
    required.update(original225_complete_expand_population=True,
        new_Int32_triangle_inputs=804, new_Int32_triangle_geometry_inputs=660,
        new_Int32_triangle_rank_inputs=126, new_Int32_triangle_rank_error_inputs=18,
        original_triangle4944_and_twelve_resource_sessions_unchanged=True,
        expand_as_both_mixed_dtype_directions=True,
        genuine_root_retention_after_public_root_release=True,
        nested_view_and_sibling_release_orders=True,
        complete_Storage_Version_alias_and_mutation_readback=True,
        complete_late_error_Owner_rollback=True)
    report = dict(schema="heptatorch.nested-options-int32-expand.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_INT32_EXPAND_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(read(paths["parent_admission"])),
        arguments={name:str(path) for name,path in paths.items()},
        complete_parent_inverse=True,
        entire_original2400_and_all_ancestor_admissions_reexecuted=True,
        complete_triangle2388_reduction2396_and_common2384_inverses_reexecuted=True,
        complete_original2400_source_admission=parent_proof,
        complete_expand_static_preflight=static,
        complete_expand_native_source_inverse=patch_proof,
        added_functions=list(patch.ADDED), changed_parent_functions=list(patch.CHANGED),
        unchanged_parent_functions=2399,
        native_int32_expand_private_functions=5,
        native_int32_expand_changed_existing_functions=1,
        whole_original_expand_function_inverses=5,
        complete_int32_expand_root_policy_count=13,
        retained_int32_expand_real_root=True,
        int32_expand_source_and_target_mixed_dispatch=True,
        all_prior_parent_bodies_except225_command_unchanged=True,
        all_original_I64_reduction_functions_unchanged=True,
        original_outer_dispatcher_unchanged=True,
        original_storage_version_root_and_release_policies_unchanged=True,
        original_non_int32_source_and_target_tensor_unchanged=True,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=families,
                            selector_offset_functions=selectors),
        opcode=225, protocol_version=1, actions={"1":"expand","2":"expand_as"},
        dtype_id=7, dtype_width=4, geometry_width=8, rank_maximum=64,
        no_gradient_only=True, no_storage_alias_substitution=True,
        required_same_image_tests=required, inputs=inputs, source_only=True,
        native_built=False, native_executed=False, actual_Torch_executed=False,
        finite_populations_executed_on_this_image=False, old_image_evidence_transferred=False,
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
        json.dumps(report, sort_keys=True, indent=2) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "entire emitted native source readback")
    print(json.dumps({key:report[key] for key in ("status","functions","source")}, sort_keys=True))


if __name__ == "__main__":
    main()
