#!/usr/bin/env python3
"""Compose private signed Int32 tril/triu onto the complete2384 binary and triangular graph source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
FUNCTIONS = 2388
PARENT_FUNCTIONS = 2384
PREFIX = "hianestedint32triangle"
ARGUMENTS = ("parent", "parent_admission")
MODULES = {
    "nested_options_binary_triangle_ad_v1/compose.py": "4d6474b3c7bc90f4e124b3d39c3493bd641cb2be837d913c04004f6c16e00456",
    "rankn_int32_triangle_v1/patch.py": "5d93c2fdb8ee3c43c8ab6320492070af9a056caba3fcaa134ce34088a58af58c",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete nested Int32 triangle: " + reason)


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
    paths = {name:Path(path).resolve(strict=True)
             for name,path in zip(ARGUMENTS,(parent,parent_admission))}
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key,value in expected.items()),
             "complete fixed input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated inputs unchanged")
        return raw
    for path,pin in MODULES.items():
        capture(CURRENT / path, dict(sha256=pin))
    parent_raw = capture(paths["parent"])
    parent_proof = json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"] == "heptatorch.nested-options-binary-triangle-ad.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedbinarytrianglead"
         and parent_proof["source"] == identity(parent_raw),
         "one exact complete binary and triangular AD2384 parent")
    previous = load(CURRENT / "nested_options_binary_triangle_ad_v1/compose.py",
                    "int32_triangle_complete_original_union_parent")
    reproduced, reproduced_proof = previous.compose(
        *(Path(parent_proof["arguments"][name]) for name in previous.ARGUMENTS))
    need(reproduced == parent_raw and reproduced_proof == parent_proof
         and parent_proof["complete_binary2375_inverse"]
         and parent_proof["complete_triangleAD2380_inverse"]
         and parent_proof["complete_common2371_inverse"]
         and parent_proof["complete_both_sibling_ancestries_reexecuted"]
         and parent_proof["common_source_and_admission_byte_identical"]
         and parent_proof["no_session_family_selector"],
         "entire2384 union and both complete2375/2380 siblings and every original ancestor reexecuted")
    for path,fact in parent_proof["inputs"].items():
        capture(path,fact)
    patch = load(CURRENT / "rankn_int32_triangle_v1/patch.py", "int32_triangle_complete_source_extension")
    static = patch.check_sources()
    candidate, proof = patch.apply(parent_raw, PARENT_FUNCTIONS)
    need(static["status"] == "PASS_COMPLETE_INT32_TRIANGLE_SOURCE_INVERSES"
         and static["whole_original_function_inverses"] == 3
         and static["whole_original_triangle_functions"] == 5
         and static["existing_raw_store_complete_inverse"]
         and static["fixed_parent_helpers"] == 32
         and static["rejected_source_control_count"] == 8
         and static["prior_unary_source_control_count"] == 7
         and proof["status"] == "PASS_COMPLETE_INT32_TRIANGLE_PARENT_AND_FUNCTION_INVERSES"
         and proof["parent"] == identity(parent_raw) and proof["source"] == identity(candidate)
         and proof["parent_functions"] == PARENT_FUNCTIONS and proof["functions"] == FUNCTIONS
         and proof["complete_parent_inverse"] and proof["unchanged_parent_functions"] == 2383
         and proof["added_functions"] == list(patch.ADDED)
         and proof["changed_functions"] == ["rankn_triangle60010_command"]
         and proof["new_opcodes"] == [] and proof["original_six_dtype_implementations_unchanged"]
         and proof["original_mask_and_fill_unchanged"] and proof["all_prior_unary_bodies_unchanged"]
         and proof["dtype_width"] == 4 and proof["geometry_width"] == 8
         and proof["rank_bounds"] == [2,64] and proof["signed_diagonal_bits"] == 64
         and proof["nonempty_element_limit"] == 16777216
         and proof["no_gradient_only"] and proof["independent_contiguous_output"],
         "complete original triangle lookup and tensor with only private Int32 routing and construction")
    for receipt in (static, proof):
        for path,fact in receipt["inputs"].items():
            capture(path,fact)
    capture(Path(__file__).resolve())
    for path,fact in inputs.items():
        need(identity(read(path)) == fact, "every complete original source and constructor unchanged")
    report = dict(schema="heptatorch.nested-options-int32-triangle.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name:str(path) for name,path in paths.items()},
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(read(paths["parent_admission"])),
        complete_parent_inverse=True,
        entire_original2384_and_all_ancestor_admissions_reexecuted=True,
        complete_triangle_static_preflight=static, complete_triangle_source_inverse=proof,
        added_functions=proof["added_functions"], changed_parent_functions=proof["changed_functions"],
        unchanged_parent_functions=2383, native_int32_triangle_imported_functions=4,
        native_int32_triangle_changed_existing_functions=1,
        original_six_dtype_implementations_unchanged=True,
        original_mask_and_fill_unchanged=True,
        all_prior_unary_and_binary_bodies_and_commands_unchanged=True,
        original_triangle_AD_training_nested_logical_factory_fill_lifetime_bodies_unchanged=True,
        original_header_handle_publication_and_error_predicates_retained=True,
        original_raw_store_whole_source_inverse_retained=True,
        opcode=60010, protocol_version=1, actions={"1":"tril", "2":"triu"},
        dtype_id=7, dtype_width=4, geometry_width=8, no_gradient_only=True,
        rank_bounds=[2,64], signed_diagonal_bits=64, nonempty_element_limit=16777216,
        required_same_image_tests=dict(original_six_dtype_forward_inputs=4944,
            complete_original_forward_physical_replay=True,
            complete_new_Int32_actual_reference_and_physical_replay=True,
            original_forward_resource_cases=12,
            new_Int32_original_resource_failure_and_same_process_recovery=True,
            complete_original_binary_I64_and_Int32_inputs=5118,
            complete_original_triangular_AD_inputs=906,
            complete_original_parent86_stages=True),
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, finite_populations_executed_on_this_image=False,
        old_image_evidence_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate, report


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
