#!/usr/bin/env python3
"""Bind complete training48 and public48 to the original and repaired four-cold admission."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/legacy_autograd_session_backward422_v1/native_binding.py"
BINDING_SHA = "a484e7c63d21c84ed1cf144b11156d13cc57ba3609fa6fc4b96db139dd3c81f9"
SOURCE = dict(bytes=7743169, sha256="2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552")
PARENT_SOURCE = dict(bytes=7734059, sha256="43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284")
ORIGINAL_NATIVE = dict(bytes=9396224, sha256="acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd")
NATIVE_IDENTITY_BINDING = "complete-original-and-repaired-two-cold-admission"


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
    need(build_report.name == "candidate.json" and binary == application / "cold-a/heptatorch"
         and application.name == "legacy-application"
         and (application.parent / "application").is_dir(),
         "exact repaired candidate report and primary ELF beside its complete original application")
    binding = module(BINDING, "legacy_session_training_complete_four_cold_reader", BINDING_SHA)
    inputs = binding.Inputs()
    inputs.read(BINDING, dict(sha256=BINDING_SHA))
    inputs.read(Path(__file__).resolve())
    gate = module(HERE / "sources.py", "legacy_session_training_complete_source_guard")
    source_proof = gate.check(inputs)
    current, inverse, selected, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(build_report)
    native = candidate["native"]
    need(type(native) is dict and set(native) == {"bytes", "sha256"}
         and type(native["bytes"]) is int and native["bytes"] > 0
         and type(native["sha256"]) is str and len(native["sha256"]) == 64
         and all(letter in "0123456789abcdef" for letter in native["sha256"]),
         "native identity is the complete actually admitted repaired ELF, with no predicted hash")
    need(selected == binary and candidate["functions"] == current["functions"] == 2487
         and candidate["complete_object_count"] == current["units"] == 44
         and candidate["native_tool_processes"] == 90
         and candidate["source"] == SOURCE and candidate["original_source"] == PARENT_SOURCE
         and candidate["selected_parent_profile"] == "canonical2483"
         and candidate["profile"] == "legacy-autograd-session2487-v1"
         and candidate["side"] == "candidate"
         and current["source_sha256"] == cold["source_sha256"] == SOURCE["sha256"]
         and current["native_sha256"] == cold["native_sha256"] == native["sha256"]
         and current["artifacts"]["heptatorch"] == native
         and identity(inputs.read(binary)) == native
         and inverse["every_original_artifact_and_cold_predicate_reexecuted"] is True
         and inverse["every_complete_native_object_and_ELF_recompared"] is True
         and inverse["all_newer_IEEE_typed_compare_bitwise_and_F32_source_bodies_preserved"] is True
         and inverse["new_version_and_explicit_mixed_routes_preserved"] is True
         and inverse["all_original_numeric_Owner_error_resource_predicates_preserved"] is True
         and inverse["original_numerical_qualification_transferred"] is False
         and inverse["original_failure_reclassified"] is False
         and inverse["original_failed_run"] == 49930625347
         and inverse["original_cold_images"] == inverse["repaired_cold_images"] == 2
         and inverse["complete_cold_images"] == 4
         and inverse["original_native_tool_processes"] == inverse["repaired_native_tool_processes"] == 90
         and inverse["complete_native_tool_processes"] == 180
         and inverse["original_native_identity"] == ORIGINAL_NATIVE
         and inverse["repaired_native_identity"] == native
         and inverse["complete_original_canonical_build"]["functions"] == 2483
         and inverse["complete_original_canonical_build"]["source_sha256"] == PARENT_SOURCE["sha256"]
         and inverse["complete_original_canonical_build"]["artifacts"]["heptatorch"] == ORIGINAL_NATIVE
         and inverse["complete_original_canonical_cold_pair"]["compared_files"] == 138
         and inverse["complete_original_canonical_cold_pair"]["actual_artifacts_compared_byte_for_byte"] is True
         and inverse["complete_original_canonical_cold_pair"]["shared_artifact_inodes_rejected"] is True
         and inverse["complete_original_canonical_cold_pair"]["receipts_independently_bound"] is True
         and cold["compared_files"] == 3 * 44 + 6
         and cold["actual_artifacts_compared_byte_for_byte"] is True
         and cold["shared_artifact_inodes_rejected"] is True
         and cold["receipts_independently_bound"] is True,
         "every complete original source, all four fresh cold images, object, stack and process predicate")
    need(gate.check(inputs) == source_proof, "all complete original and receiving predicates unchanged")
    complete_inputs = inputs.recheck()
    return dict(profile="legacy-autograd-session2487-v1",
        functions=2487, source_sha256=SOURCE["sha256"], native_sha256=native["sha256"],
        paired_build_report=identity(inputs.read(build_report)),
        source_inverse_regenerated=True, complete_files_rechecked=len(complete_inputs),
        counts=dict(functions=2487, original_functions=2483, objects_per_cold=44, fresh_colds=4,
                    original_colds=2, repaired_colds=2, compiler_linker_processes_per_cold=45,
                    original_compiler_linker_processes=90, repaired_compiler_linker_processes=90,
                    total_compiler_linker_processes=180),
        native_identity=native, native_identity_binding=NATIVE_IDENTITY_BINDING,
        complete_current_build=current, complete_current_candidate=candidate,
        complete_original_cold_and_source_admission=inverse,
        complete_two_cold_comparison=cold, complete_training_source_admission=source_proof,
        complete_inputs=complete_inputs,
        original2322_numerical_qualification_transferred=False,
        original2483_numerical_qualification_transferred=False,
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
    print(json.dumps(dict(status="PASS_COMPLETE_LEGACY_SESSION2487_TRAINING48_FOUR_COLD_SOURCE_ADMISSION",
        functions=result["functions"], source_sha256=result["source_sha256"],
        native_sha256=result["native_sha256"], complete_files_rechecked=result["complete_files_rechecked"],
        native_executed=False, actual_Torch_executed=False, runtime_qualified=False), sort_keys=True))


if __name__ == "__main__":
    main()
