#!/usr/bin/env python3
"""Bind the unchanged training48 predicates to the complete canonical2483 cold pair."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/canonical_leaf2483_binary_v1/binding.py"
BINDING_SHA = "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"
SOURCE = dict(bytes=7734059, sha256="43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284")
NATIVE = dict(bytes=9396224, sha256="acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd")


def need(value, message):
    if not value:
        raise ValueError("complete canonical2483 training admission: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or identity(raw)["sha256"] == expected, "whole pinned module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "complete module unchanged while loading")
    return value


def bind(binary, build_report):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated Python -I -S -B")
    binary = Path(binary).resolve(strict=True)
    build_report = Path(build_report).resolve(strict=True)
    application = build_report.parent
    need(build_report.name == "candidate.json" and binary == application / "cold-a/heptatorch",
         "exact candidate report and its primary actual cold ELF")
    binding = module(BINDING, "canonical2483_training_complete_shared_cold_reader", BINDING_SHA)
    inputs = binding.Inputs()
    inputs.read(BINDING, dict(sha256=BINDING_SHA))
    inputs.read(Path(__file__).resolve())
    gate = module(HERE / "sources.py", "canonical2483_training_complete_source_guard")
    source_proof = gate.check(inputs)
    current, inverse, selected, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(build_report)
    need(selected == binary and candidate["functions"] == current["functions"] == 2483
         and candidate["complete_object_count"] == current["units"] == 44
         and candidate["native_tool_processes"] == 90
         and candidate["source"] == SOURCE and candidate["native"] == NATIVE
         and candidate["selected_parent_profile"] == "2483"
         and candidate["side"] == "candidate"
         and current["source_sha256"] == cold["source_sha256"] == SOURCE["sha256"]
         and current["native_sha256"] == cold["native_sha256"] == NATIVE["sha256"]
         and identity(inputs.read(binary)) == NATIVE
         and inverse["every_original_artifact_and_cold_predicate_reexecuted"] is True
         and inverse["every_complete_native_object_and_ELF_recompared"] is True
         and inverse["all_newer_IEEE_typed_compare_bitwise_and_F32_source_bodies_preserved"] is True
         and inverse["original_numerical_qualification_transferred"] is False
         and cold["compared_files"] == 3 * 44 + 6
         and cold["actual_artifacts_compared_byte_for_byte"] is True
         and cold["shared_artifact_inodes_rejected"] is True
         and cold["receipts_independently_bound"] is True,
         "every complete original source, both fresh cold images, object, stack and process predicate")
    need(gate.check(inputs) == source_proof, "all complete original and receiving predicates unchanged")
    complete_inputs = inputs.recheck()
    return dict(profile="public-leaf-canonical-handle2483-v1",
        functions=2483, source_sha256=SOURCE["sha256"], native_sha256=NATIVE["sha256"],
        paired_build_report=identity(inputs.read(build_report)),
        source_inverse_regenerated=True, complete_files_rechecked=len(complete_inputs),
        counts=dict(functions=2483, objects_per_cold=44, fresh_colds=2,
                    compiler_linker_processes_per_cold=45, total_compiler_linker_processes=90),
        complete_current_build=current, complete_current_candidate=candidate,
        complete_original_cold_and_source_admission=inverse,
        complete_two_cold_comparison=cold, complete_training_source_admission=source_proof,
        complete_inputs=complete_inputs,
        original2322_numerical_qualification_transferred=False,
        native_executed_by_admission=False, actual_Torch_executed_by_admission=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = bind(args.runtime, args.build_report)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status="PASS_COMPLETE_CANONICAL2483_TRAINING48_COLD_SOURCE_ADMISSION",
        functions=result["functions"], source_sha256=result["source_sha256"],
        native_sha256=result["native_sha256"], complete_files_rechecked=result["complete_files_rechecked"],
        native_executed=False, actual_Torch_executed=False, runtime_qualified=False), sort_keys=True))


if __name__ == "__main__":
    main()
