#!/usr/bin/env python3
"""Compose signed Int32 add, subtract and multiply onto the complete unary2371 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
FUNCTIONS = 2375
PARENT_FUNCTIONS = 2371
PREFIX = "hianestedint32binary"
ARGUMENTS = ("parent", "parent_admission")
MODULES = {
    "nested_options_int32_unary_v1/compose.py": "3d2f3bb984f2afd0db97092b58e470c94d9bfb46ae496cb1a327703a57ac466b",
    "rankn_int32_binary_v1/patch.py": "68f7847b6407f3e3e5e3a53536956fb50afbaaae40a072d8e6725d23dde3a225",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete nested Int32 binary: " + reason)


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
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-unary.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedint32unary"
         and parent_proof["source"] == identity(parent_raw),
         "one exact complete signed Int32 unary2371 parent")
    previous = load(CURRENT / "nested_options_int32_unary_v1/compose.py",
                    "binary_complete_original_unary_parent")
    reproduced, reproduced_proof = previous.compose(
        *(Path(parent_proof["arguments"][name]) for name in previous.ARGUMENTS))
    need(reproduced == parent_raw and reproduced_proof == parent_proof
         and parent_proof["complete_parent_inverse"]
         and parent_proof["entire_original2366_and_all_ancestor_admissions_reexecuted"]
         and parent_proof["old_I64_unary_implementation_unchanged"]
         and parent_proof["original_triangle_training_nested_AD_logical_factory_fill_lifetime_bodies_unchanged"],
         "entire2371 source and every original2366/2360/2345/unary ancestor reexecuted")
    for path,fact in parent_proof["inputs"].items():
        capture(path,fact)
    patch = load(CURRENT / "rankn_int32_binary_v1/patch.py", "binary_complete_source_extension")
    static = patch.check_sources()
    candidate, proof = patch.apply(parent_raw, PARENT_FUNCTIONS)
    need(static["status"] == "PASS_COMPLETE_INT32_BINARY_SOURCE_INVERSES"
         and static["whole_original_function_inverses"] == 4
         and static["existing_four_byte_helper_inverses"] == 3
         and static["fixed_parent_helpers"] == 33
         and static["rejected_source_control_count"] == 7
         and static["prior_unary_source_control_count"] == 7
         and proof["status"] == "PASS_COMPLETE_INT32_BINARY_PARENT_AND_FUNCTION_INVERSES"
         and proof["parent"] == identity(parent_raw) and proof["source"] == identity(candidate)
         and proof["parent_functions"] == PARENT_FUNCTIONS and proof["functions"] == FUNCTIONS
         and proof["complete_parent_inverse"] and proof["unchanged_parent_functions"] == 2370
         and len(proof["added_functions"]) == 4
         and proof["changed_functions"] == ["rankn_i64_default_command"]
         and proof["new_opcodes"] == [] and proof["old_I64_implementation_unchanged"]
         and proof["all_prior_unary_bodies_unchanged"]
         and proof["dtype_width"] == 4 and proof["geometry_width"] == 8,
         "complete original default binary functions and one exact validated-call extension")
    for receipt in (static, proof):
        for path,fact in receipt["inputs"].items():
            capture(path,fact)
    capture(Path(__file__).resolve())
    for path,fact in inputs.items():
        need(identity(read(path)) == fact, "every complete original source and constructor unchanged")
    report = dict(schema="heptatorch.nested-options-int32-binary.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name:str(path) for name,path in paths.items()},
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(read(paths["parent_admission"])),
        complete_parent_inverse=True,
        entire_original2371_and_all_ancestor_admissions_reexecuted=True,
        complete_binary_static_preflight=static, complete_binary_source_inverse=proof,
        added_functions=proof["added_functions"], changed_parent_functions=proof["changed_functions"],
        unchanged_parent_functions=2370, native_binary_imported_functions=4,
        native_binary_changed_existing_functions=1,
        old_I64_binary_implementation_unchanged=True,
        all_prior_unary_bodies_and_command_unchanged=True,
        original_header_handle_publication_and_error_predicates_retained=True,
        original_triangle_training_nested_AD_logical_factory_fill_lifetime_bodies_unchanged=True,
        original_four_byte_storage_and_layout_helper_inverses_retained=True,
        opcode=150, protocol_version=1, actions={"1":"add", "2":"sub", "3":"mul"},
        dtype_id=7, dtype_width=4, geometry_width=8, same_dtype_no_gradient_only=True,
        required_same_image_tests=dict(original_I64_fixture_pairs=2559,
            original_I64_matrix_operations=7677, adapted_Int32_fixture_pairs=2559,
            adapted_Int32_matrix_operations=7677,
            both_entire_raw_replay_and_geometry_cases=True,
            both_real56MiB_resource_failures_and_same_process_recovery=True,
            all_prior_unary_triangle_and_parent_regressions=True),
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
