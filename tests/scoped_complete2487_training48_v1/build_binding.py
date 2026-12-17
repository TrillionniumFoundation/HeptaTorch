#!/usr/bin/env python3
"""Bind complete training48 and public48 to the full guarded2487 parent/candidate four-cold admission."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/scoped_complete2487_v1/admission.py"
BINDING_SHA = "255adeff1f404c88beef8e314d1b07b35f1d88914ea03856bbf454c4e9aea2de"
SOURCE = dict(bytes=7744000, sha256="b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304")
PARENT_SOURCE = dict(bytes=7743997, sha256="a1ecae31e33faca0edbc76ae2b54387c36ba1f007e372f7ab8aabd20e299cffc")
BASE_SOURCE = dict(bytes=7743169, sha256="2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552")
NATIVE_IDENTITY_BINDING = "complete-guarded2487-parent-and-candidate-four-cold-admission"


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
    parent_application = application.parent / "parent"
    need(build_report.name == "candidate.json" and binary == application / "cold-a/heptatorch"
         and application.name == "candidate" and parent_application.is_dir(),
         "exact guarded candidate and its separate complete parent four-cold root")
    binding = module(BINDING, "scoped_complete2487_training_complete_four_cold_reader", BINDING_SHA)
    input_binding = module(ROOT / "tests/canonical_leaf2483_binary_v1/binding.py",
        "scoped_training_original_complete_input_reader",
        "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89")
    inputs = input_binding.Inputs()
    inputs.read(BINDING, dict(sha256=BINDING_SHA))
    inputs.read(Path(input_binding.__file__).resolve(),
        dict(sha256="36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"))
    inputs.read(Path(__file__).resolve())
    gate = module(HERE / "sources.py", "scoped_complete2487_training_complete_source_guard")
    source_proof = gate.check(inputs)
    paired = binding.admit(parent_application, application)
    for path, fact in paired["complete_input_bindings"].items():
        inputs.read(Path(path), {key: fact[key] for key in ("bytes", "sha256")})
    for side, directory in (("parent", parent_application), ("candidate", application)):
        for relative, fact in paired["complete_cold_inventories"][side].items():
            inputs.read(directory / relative, {key: fact[key] for key in ("bytes", "sha256")})
    candidate = inputs.json(build_report)
    current = inputs.json(application / "cold-a/build.json")
    selected = paired["sides"]["candidate"]
    original = paired["sides"]["parent"]
    native = candidate["native"]
    need(type(native) is dict and set(native) == {"bytes", "sha256"}
         and type(native["bytes"]) is int and native["bytes"] > 0
         and type(native["sha256"]) is str and len(native["sha256"]) == 64
         and all(letter in "0123456789abcdef" for letter in native["sha256"]),
         "native identity is the complete actually admitted guarded ELF, with no predicted hash")
    need(paired["schema"] == "heptatorch.scoped-complete2487.paired-build-admission.v1"
         and paired["status"] == "PASS_COMPLETE_SCOPED2487_PAIRED_SOURCE_FOUR_COLD_IMAGES_AND_ORIGINAL_BUILD_READERS"
         and paired["complete_objects_read"] == 176
         and paired["native_compile_link_processes"] == 180
         and paired["unchanged_source_and_object_units"] == 42
         and paired["changed_source_and_object_units"] == ["scope_complete2487_02", "scope_complete2487_13"]
         and paired["original_compiler_limits_unchanged"] is paired["original_stack_limits_unchanged"] is True
         and paired["native_executed_by_reader"] is paired["Torch_executed_by_reader"] is False
         and paired["old_runtime_qualification_transferred"] is paired["runtime_qualified"] is False
         and paired["public_qualification"] == "HOLD"
         and original["root"] == str(parent_application) and selected["root"] == str(application)
         and original["source"] == PARENT_SOURCE and selected["source"] == SOURCE
         and selected["native"] == native
         and paired["complete_legacy2487_base_derivation"]["base_source"] == BASE_SOURCE
         and paired["complete_legacy2487_base_derivation"]["native_executed"] is False
         and paired["complete_legacy2487_base_derivation"]["old_runtime_qualification_transferred"] is False,
         "whole current parent/candidate source proof, all176 objects, all180 processes and unchanged original limits")
    need(candidate["schema"] == "heptatorch.scoped-complete2487.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE_SCOPED2487_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["functions"] == candidate["parent_functions"] == current["functions"] == 2487
         and candidate["complete_object_count"] == current["units_planned"] == len(current["units"]) == 44
         and candidate["native_tool_processes"] == selected["native_compile_link_processes"] == 90
         and candidate["source"] == candidate["candidate_source"] == SOURCE
         and candidate["original_source"] == PARENT_SOURCE
         and candidate["selected_parent_profile"] == "2487"
         and candidate["profile"] == current["profile"] == "scoped-complete2487-v1"
         and candidate["side"] == "candidate"
         and current["source_sha256"] == SOURCE["sha256"]
         and current["native_sha256"] == native["sha256"]
         and identity(inputs.read(binary)) == native
         and selected["complete_side_report"] == identity(inputs.read(build_report))
         and selected["complete_actual_source_proof"] == candidate["complete_source_proof"]
         and selected["source_admission"] == candidate["complete_source_admission"]
         and selected["whole_source_inverse_replayed"] is original["whole_source_inverse_replayed"] is True
         and len(selected["cold_builds"]) == len(original["cold_builds"]) == 2,
         "complete selected candidate and both original-limit fresh cold pairs bind the actual numerical ELF")
    for side in (original, selected):
        need(side["native_compile_link_processes"] == 90
             and all(row["native_compile_link_processes"] == 45 and len(row["units"]) == 44
                     and row["native"] == side["native"] for row in side["cold_builds"]),
             "all four complete original portable object, link, stack, EOF and process readers")
    need(gate.check(inputs) == source_proof, "all complete original and receiving predicates unchanged")
    complete_inputs = inputs.recheck()
    return dict(profile="scoped-complete2487-v1",
        functions=2487, source_sha256=SOURCE["sha256"], native_sha256=native["sha256"],
        paired_build_report=identity(inputs.read(build_report)),
        source_inverse_regenerated=True, complete_files_rechecked=len(complete_inputs),
        counts=dict(functions=2487, original_functions=2487, objects_per_cold=44, fresh_colds=4,
                    original_colds=2, repaired_colds=2, compiler_linker_processes_per_cold=45,
                    original_compiler_linker_processes=90, repaired_compiler_linker_processes=90,
                    total_compiler_linker_processes=180),
        native_identity=native, native_identity_binding=NATIVE_IDENTITY_BINDING,
        complete_current_build=current, complete_current_candidate=candidate,
        complete_four_cold_admission=paired,
        complete_parent_cold_builds=original["cold_builds"],
        complete_candidate_cold_builds=selected["cold_builds"],
        complete_training_source_admission=source_proof, complete_inputs=complete_inputs,
        original2322_numerical_qualification_transferred=False,
        original2483_numerical_qualification_transferred=False,
        original_legacy2487_numerical_qualification_transferred=False,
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
    print(json.dumps(dict(status="PASS_COMPLETE_SCOPED2487_TRAINING48_FOUR_COLD_SOURCE_ADMISSION",
        functions=result["functions"], source_sha256=result["source_sha256"],
        native_sha256=result["native_sha256"], complete_files_rechecked=result["complete_files_rechecked"],
        native_executed=False, actual_Torch_executed=False, runtime_qualified=False), sort_keys=True))


if __name__ == "__main__":
    main()
