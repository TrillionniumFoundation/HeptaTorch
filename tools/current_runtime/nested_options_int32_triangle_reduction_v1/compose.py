#!/usr/bin/env python3
"""Compose complete2388 Int32 triangle and2396 reduction siblings over their exact2384 source."""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2400
PARENT_FUNCTIONS = 2388
COMMON_FUNCTIONS = 2384
REDUCTION_FUNCTIONS = 2396
PREFIX = "hianestedint32trianglereduction"
ARGUMENTS = ("parent", "parent_admission")
MODULES = {
    "nested_options_int32_triangle_v1/compose.py": "a4686615d18176e4fc60b86b3c05988eb5bfccef78879c327c884118ec015019",
    "rankn_int32_reduction_v1/patch.py": "53ec703861e91587686877c55bff8d946670e35002c8a44b17abb9c177d9cde8",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete nested Int32 triangle and reduction: " + reason)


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
         all(getattr(before, key) == getattr(after, key) for key in fields), "stable whole source input")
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
        need(inputs.setdefault(str(path), fact) == fact, "every complete repeated source remains unchanged")
        return raw
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    parent_raw = capture(paths["parent"])
    parent_proof = json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-triangle.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedint32triangle"
         and parent_proof["source"] == identity(parent_raw),
         "one complete actual2388 Int32 triangle, binary and original AD parent")
    previous = load(CURRENT / "nested_options_int32_triangle_v1/compose.py",
                    "int32_reduction_complete2388_parent")
    reproduced, reproduced_proof = previous.compose(
        *(Path(parent_proof["arguments"][name]) for name in previous.ARGUMENTS))
    need(reproduced == parent_raw and reproduced_proof == parent_proof
         and parent_proof["complete_parent_inverse"]
         and parent_proof["entire_original2384_and_all_ancestor_admissions_reexecuted"]
         and parent_proof["original_six_dtype_implementations_unchanged"]
         and parent_proof["original_mask_and_fill_unchanged"]
         and parent_proof["all_prior_unary_and_binary_bodies_and_commands_unchanged"]
         and parent_proof["original_triangle_AD_training_nested_logical_factory_fill_lifetime_bodies_unchanged"],
         "entire2388 source and every2384/2375/2380/common2371 ancestor reexecuted")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)
    common_raw = capture(parent_proof["arguments"]["parent"], parent_proof["parent"])
    common_admission_raw = capture(parent_proof["arguments"]["parent_admission"], parent_proof["parent_admission"])
    common_proof = json.loads(common_admission_raw)
    need(common_proof["schema"] == "heptatorch.nested-options-binary-triangle-ad.source.v1"
         and common_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_SOURCE_INVERSES"
         and common_proof["functions"] == COMMON_FUNCTIONS
         and common_proof["source"] == identity(common_raw)
         and common_proof["complete_binary2375_inverse"]
         and common_proof["complete_triangleAD2380_inverse"]
         and common_proof["complete_common2371_inverse"]
         and common_proof["complete_both_sibling_ancestries_reexecuted"]
         and common_proof["common_source_and_admission_byte_identical"],
         "complete exact2384 common source already reconstructed by the full2388 parent")
    patch = load(CURRENT / "rankn_int32_reduction_v1/patch.py",
                 "int32_reduction_full_original2396_extension")
    static = patch.check_sources()
    need(static["status"] == "PASS_COMPLETE_INT32_REDUCTION_SOURCE_INVERSES"
         and static["kernels"] == 11 and static["eventual_added_functions"] == 12
         and static["whole_original_function_inverses"] == 8
         and static["authored_complete_helpers"] == 4
         and static["original_I64_complete_functions"] == 30
         and static["fixed_parent_helpers"] == 33
         and static["rejected_source_control_count"] == 12
         and static["prior_binary_source_controls"]["rejected_source_control_count"] == 7
         and static["prior_binary_source_controls"]["prior_unary_source_control_count"] == 7
         and static["complete_original_I64_implementation_preserved"]
         and static["full_parent_collision_scan_required_before_composition"]
         and static["complete_parent_reconstruction_required"],
         "complete original reduction/binary/unary inverses and all source corruption controls")
    reduced_raw, reduction_proof = patch.apply(common_raw, COMMON_FUNCTIONS)
    need(reduction_proof["status"] == "PASS_COMPLETE_INT32_REDUCTION_PARENT_AND_FUNCTION_INVERSES"
         and reduction_proof["parent"] == identity(common_raw)
         and reduction_proof["source"] == identity(reduced_raw)
         and reduction_proof["parent_functions"] == COMMON_FUNCTIONS
         and reduction_proof["functions"] == REDUCTION_FUNCTIONS
         and reduction_proof["added_functions"] == list(patch.ADDED)
         and reduction_proof["changed_functions"] == ["command"]
         and reduction_proof["unchanged_parent_functions"] == COMMON_FUNCTIONS - 1
         and reduction_proof["complete_parent_inverse"]
         and reduction_proof["all_original_I64_reduction_implementations_and_refusals_unchanged"]
         and reduction_proof["all_other_parent_functions_unchanged"]
         and reduction_proof["old_opcodes_preserved"] == [148,151,152]
         and reduction_proof["sign_extension_precedes_I64_accumulation"]
         and reduction_proof["explicit_Int32_accumulation_modulo32"],
         "complete independent2396 reduction sibling over the identical2384 common source")
    for receipt in (static, reduction_proof):
        for path, fact in receipt["inputs"].items():
            capture(path, fact)
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_reduction_full_union_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_reduction_full_union_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "int32_reduction_full_union_call_audit")
    before, common, reduced = map(primitives.functions, (parent_raw, common_raw, reduced_raw))
    need(tuple(map(len, (before, common, reduced))) == (PARENT_FUNCTIONS, COMMON_FUNCTIONS, REDUCTION_FUNCTIONS)
         and all(HEADER + b"".join(parts.values()) == raw
                 for parts, raw in ((before,parent_raw),(common,common_raw),(reduced,reduced_raw))),
         "all three complete ordered HIA source populations without unparsed bytes")
    collision_scan = patch.require_vacant_opcode(before)
    triangle_added = tuple(parent_proof["added_functions"])
    need(len(triangle_added) == 4 and tuple(before) == (*common, *triangle_added)
         and parent_proof["changed_parent_functions"] == ["rankn_triangle60010_command"]
         and {name for name in common if common[name] != before[name]} == {"rankn_triangle60010_command"}
         and not set(patch.ADDED) & set(before)
         and before["command"] == common["command"],
         "the exact four triangle additions and one disjoint60010 change preserve the whole outer dispatcher")
    need(tuple(reduced) == (*common, *patch.ADDED)
         and {name for name in common if reduced[name] != common[name]} == {"command"},
         "the reduction sibling has only its exact twelve additions and complete outer router replacement")
    reduction_suffix = b"".join(reduced[name] for name in patch.ADDED)
    need(reduced_raw == primitives.once(common_raw, common["command"], reduced["command"]) + reduction_suffix,
         "every byte of the full2396 sibling has the declared common source and suffix")
    candidate = primitives.once(parent_raw, before["command"], reduced["command"]) + reduction_suffix
    after = primitives.functions(candidate)
    need(tuple(after) == (*before, *patch.ADDED) and len(after) == FUNCTIONS
         and HEADER + b"".join(after.values()) == candidate
         and {name for name in before if after[name] != before[name]} == {"command"}
         and all(after[name] == reduced[name] for name in patch.ADDED)
         and all(after[name] == before[name] for name in triangle_added)
         and after["rankn_triangle60010_command"] == before["rankn_triangle60010_command"],
         "complete2400 union preserves every prior2388 body except its explicit outer router")
    need(candidate.endswith(reduction_suffix)
         and primitives.once(candidate[:-len(reduction_suffix)], after["command"], before["command"]) == parent_raw,
         "whole2400-to2388 parent inverse")
    recovered_reduction = HEADER + b"".join(
        common[name] if name == "rankn_triangle60010_command" else body
        for name, body in after.items() if name not in triangle_added)
    need(recovered_reduction == reduced_raw,
         "whole2400-to2396 sibling inverse retains all reduction bodies and recovers the original60010 command")
    recovered_common = primitives.once(recovered_reduction[:-len(reduction_suffix)],
                                      reduced["command"], common["command"])
    need(recovered_common == common_raw, "whole2400-to2384 common source inverse")
    need(primitives.rename(after[patch.ALIAS], patch.ALIAS, "command") == before["command"],
         "every previous public route remains in the complete renamed outer dispatcher")
    for name in reduction_proof["exact_original_I64_reduction_functions"]:
        need(after[name] == before[name] == reduced[name], "whole original I64 reduction preserved: " + name)
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "every complete native signature bounded")
    need(primitives.external(after) == primitives.external(before),
         "no additional external runtime dependency")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    audit = calls.audit(after, calls.functions(rng))
    closures = {name: primitives.closure(after, name) for name in patch.KERNELS}
    required = {name for row in closures.values() for name in row["functions"] if name in before}
    need("command" not in required and all(after[name] == before[name] for name in required),
         "all actual transitive reduction helpers retain complete receiving bodies")
    helper_bodies = {name: dict(identity=identity(after[name]), abi=primitives.abi(after[name]),
                               whole_receiving_body_unchanged=True) for name in sorted(required)}
    families = {name: sorted(set(primitives.direct(body)) & {"ua_family","tosgd_family"})
                for name,body in after.items() if set(primitives.direct(body)) & {"ua_family","tosgd_family"}}
    selectors = [name for name,body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}',body)]
    need(not families and not selectors
         and not any(name.startswith(("ua_","ua2019_","ua2071_","ua2077_")) for name in after),
         "whole2400 source retains per-node dispatch without session family selection")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged")
    report = dict(schema="heptatorch.nested-options-int32-triangle-reduction.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(read(paths["parent_admission"])),
        arguments={name:str(path) for name,path in paths.items()},
        common_functions=COMMON_FUNCTIONS, common=identity(common_raw),
        reduction_sibling_functions=REDUCTION_FUNCTIONS, reduction_sibling=identity(reduced_raw),
        complete_parent_inverse=True, complete_triangle2388_inverse=True,
        complete_reduction2396_inverse=True, complete_common2384_inverse=True,
        entire_original2388_and_all_ancestor_admissions_reexecuted=True,
        independent_reduction2396_reconstructed_over_exact_common2384=True,
        complete_reduction_static_preflight=static, complete_reduction_sibling_source_inverse=reduction_proof,
        complete_actual2388_opcode_collision_scan=collision_scan,
        added_functions=list(patch.ADDED), changed_parent_functions=["command"],
        unchanged_parent_functions=2387,
        native_int32_reduction_imported_functions=11, native_int32_reduction_fallback_aliases=1,
        native_int32_reduction_changed_existing_functions=1,
        whole_current_dispatcher_inverse=dict(original=identity(before["command"]),
            alias=identity(after[patch.ALIAS]), complete_original_function_inverse=True),
        all_original_I64_reduction_implementations_and_refusals_unchanged=True,
        old_reduction_opcodes_preserved=[148,151,152],
        complete_original_I64_reduction_functions=reduction_proof["exact_original_I64_reduction_functions"],
        original_int32_triangle_binary_unary_AD_training_nested_logical_factory_fill_bodies_unchanged=True,
        complete_transitive_helper_bodies=helper_bodies, complete_call_closures=closures,
        complete_call_audit=audit, no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS,family_callees=families,selector_offset_functions=selectors),
        opcode=60016,protocol_version=1,actions={"1":"sum","2":"prod","3":"amin","4":"amax"},
        input_dtype_id=7,default_arithmetic_dtype_id=2,extrema_dtype_id=7,
        explicit_arithmetic_dtype_ids=[2,7],data_width=4,geometry_width=8,rank_maximum=64,
        sign_extension_precedes_I64_accumulation=True,explicit_Int32_accumulation_modulo32=True,
        no_gradient_only=True,multi_axis_product_unsupported=True,empty_product_tuple_unsupported=True,
        no_dimension_product_keepdim_unsupported=True,
        required_same_image_tests=dict(
            original_I64_all_axis_inputs=1263,original_I64_all_axis_requests=5052,
            original_I64_single_axis_inputs=1334,original_I64_single_axis_requests=108368,
            original_I64_multiple_axis_inputs=489,original_I64_multiple_axis_requests=47694,
            full_new_Int32_geometry_and_output_dtype_matrix=True,
            full_physical_Owner_and_alias_and_refusal_replay=True,original_56MiB_resource_and_recovery_gates=True,
            original_six_dtype_triangle4944_and_resource12=True,new_Int32_triangle_full_population=True,
            original_binary_I64_Int32_5118=True,original_triangle_AD906=True,all_original_parent86_stages=True),
        inputs=inputs,source_only=True,native_built=False,native_executed=False,actual_Torch_executed=False,
        finite_populations_executed_on_this_image=False,old_image_evidence_transferred=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return candidate,report


def main():
    need(__debug__, "all source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS,"output"):
        parser.add_argument("--"+name.replace("_","-"),type=Path,required=True)
    args = parser.parse_args()
    source,report = compose(args.parent,args.parent_admission)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    need(read(args.output / "aggregate.hepta") == source, "entire emitted native source readback")
    print(json.dumps({key:report[key] for key in ("status","functions","source")},sort_keys=True))


if __name__ == "__main__":
    main()
