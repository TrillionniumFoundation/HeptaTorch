#!/usr/bin/env python3
"""Prepare the unchanged direct-view96 numerical loop for the complete 2831 ELF."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIXED_MANIFEST = "39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46"
COMMON_SHA = "a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    if path.read_bytes() != raw:
        raise ValueError("whole producer changed during import")
    return module


def prepare(repository, binary, build_report, restored, actual, output, build_binding=None):
    repository = Path(repository).resolve(strict=True)
    binary = Path(binary).resolve(strict=True)
    build_report = Path(build_report).resolve(strict=True)
    restored = Path(restored).resolve(strict=True)
    actual = Path(actual).resolve(strict=True)
    output = Path(output).absolute()
    adapter = load(HERE / "native96_adapter.py", "view2831_complete_native96_adapter")
    need, pin = adapter.need, adapter.pin
    need(repository == ROOT, "the explicit repository is the complete current producer checkout")
    original_inputs, original_proof = adapter.check_originals()
    old_prepare = load(adapter.ORIGINAL / "prepare.py", "view2831_complete_original_native_prepare")
    fixed = repository / "tests/fixed_torch_ci_v2"
    if hashlib.sha256((fixed / "common.py").read_bytes()).hexdigest() != COMMON_SHA:
        raise ValueError("whole original physical-input and receipt predicates before import")
    common = old_prepare.load_common(fixed / "common.py")
    fixed_inputs = common.source_manifest(fixed, FIXED_MANIFEST)
    binding_path = (HERE.parent / "binding.py") if build_binding is None else Path(build_binding).resolve(strict=True)
    binding = load(binding_path, "view2831_complete_build_binding")
    cold = binding.bind(build_report, binary)
    need(cold["functions"] == 2831 and cold["units"] == 54 and cold["external_inputs"] == 14
         and cold["source_sha256"] == adapter.SOURCE
         and cold["exact_full_artifact_reader"] and cold["exact_source_reconstructed"]
         and cold["independent_complete_parent_byte_inverse"]
         and cold["independent_complete_second_parent_byte_inverse"]
         and cold["independent_complete_common_ancestor_byte_inverse"]
         and not cold["component_numerical_qualification_transferred"],
         "complete actual 2831 cold build, full artifacts and independent three-source inverses")
    inputs = dict(fixed_inputs)
    inputs.update({path: common.identity(path) for path in original_inputs})
    for path in [Path(__file__).resolve(), HERE / "native96_adapter.py", *binding.source_paths()]:
        inputs[str(path)] = common.identity(path)
    need(not output.exists(), "fresh complete native96 producer directory")
    source = output / "source"
    source.mkdir(parents=True, exist_ok=False)
    index_path = repository / "reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json"
    index = json.loads(common.read(index_path, old_prepare.INDEX))
    inputs[str(index_path)] = common.identity(index_path)
    restoration_path = restored / "report.json"
    restoration = json.loads(common.read(restoration_path))
    need(restoration["status"] == "PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_RESTORED_NORMAL4_PURE"
         and restoration["complete_original_files"] == 2293
         and restoration["complete_original_bytes"] == 505889723,
         "complete original normal4 corpus and its independent original pure readback")
    inputs[str(restoration_path)] = common.identity(restoration_path)
    copied = {}
    for name, wanted in old_prepare.HELPERS.items():
        logical = index["native_root"] + "/source/" + name
        expected = index["files"][logical]
        need({key: expected[key] for key in ("bytes", "sha256")} == wanted,
             "fixed original complete helper pin")
        path = restored / "tree" / logical.lstrip("/")
        row = common.identity(path)
        need(common.simple(row) == wanted and row["mode"] == expected["mode"],
             "entire original helper and original mode")
        raw = common.read(path, wanted)
        helper_inverse = None
        if name == "cloud_binding.py":
            raw, helper_inverse = adapter.streaming_binding(raw)
        delivered = pin(raw)
        target = source / name
        with target.open("xb") as stream:
            stream.write(raw)
        os.chmod(target, expected["mode"])
        need(common.simple(common.identity(target)) == delivered
             and common.identity(target)["mode"] == expected["mode"],
             "complete delivered helper and original mode; report writer has a full original inverse")
        inputs[str(path)] = row
        copied[name] = dict(original=str(path), pin=wanted, mode=expected["mode"],
            delivered=delivered, original_byte_identical=raw == common.read(path, wanted),
            complete_original_inverse=helper_inverse)
    reference_path = actual / "report.json"
    reference = json.loads(common.read(reference_path))
    need(reference["status"] == old_prepare.FAMILIES["directview96"]["reference_status"]
         and reference["actual_torch_executed"] is True and reference["native_executed"] is False
         and reference["installation_files"] == 17467 and reference["wheel_members"] == 12567,
         "complete new actual96 reference; original full custody is revalidated by the native entry")
    inputs[str(reference_path)] = common.identity(reference_path)
    reader = actual / "source/read_actual.py"
    reader_row = common.identity(reader)
    inputs[str(reader)] = reader_row
    profile = ("from pathlib import Path\n"
        + "BINARY=Path(" + repr(str(binary)) + ")\n"
        + "BUILD_REPORT=Path(" + repr(str(build_report)) + ")\n"
        + "BUILD_BINDING=Path(" + repr(str(binding_path)) + ")\n"
        + "BUILD_BINDING_SHA=" + repr(common.identity(binding_path)["sha256"]) + "\n"
        + "SOURCE=" + repr(adapter.SOURCE) + "\n"
        + "NATIVE=" + repr(cold["native_sha256"]) + "\n"
        + "ACTUAL=Path(" + repr(str(actual)) + ")\n"
        + "FIXED_CODE=Path(" + repr(str(repository / "tests/fixed_torch_ci_v2")) + ")\n"
        + "ACTUAL_READER_SHA=" + repr(reader_row["sha256"]) + "\n").encode()
    with (source / "profile.py").open("xb") as stream:
        stream.write(profile)
    native, native_proof = adapter.native(pin(profile)["sha256"])
    with (source / "run.py").open("xb") as stream:
        stream.write(native)
    for old, new in (("matrix-direct96.py", "matrix_observer.py"),
                     ("reference-admission.py", "reference_admission.py")):
        raw = common.read(adapter.ORIGINAL / old)
        with (source / new).open("xb") as stream:
            stream.write(raw)
    bootstrap, bootstrap_proof = adapter.bootstrap(restored, source, repository, binary, cold["native_sha256"])
    with (source / "bootstrap.py").open("xb") as stream:
        stream.write(bootstrap)
    common.save(source / "native-source-inverse.json", dict(
        schema="heptatorch.typed-view2831.native96-source-derivation.v1", cases=96,
        original_source_proof=original_proof, native=native_proof, bootstrap=bootstrap_proof,
        profile=pin(profile), copied_original_helpers=copied,
        complete_original_case_loop_byte_identical=True,
        complete_original_matrix_and_reference_admission_byte_identical=True,
        complete_original_numerical_and_complete_owner_byte_predicates_retained=True,
        acquisition_observer_contract="heptatorch.complete-owner-publication-observer.v2",
        original_cross_mutating_command_host_pointer_premise_corrected=True,
        full_build_reader_is_the_actual_complete_2831_reader=True,
        prior_numerical_PASS_transferred=False))
    common.save(source / "source-inputs.json", inputs)
    common.save(output / "complete-build-preparation-admission.json", cold)
    common.unchanged(inputs)
    need(binding.bind(build_report, binary) == cold, "whole actual build unchanged across source preparation")
    result = dict(status="PASS_COMPLETE_2831_NATIVE96_PREPARATION_ONLY", source=str(source), cases=96,
        inputs=inputs, profile=pin(profile), native_source=pin(native), bootstrap=pin(bootstrap),
        complete_original_numerical_case_loop_preserved=True,
        copied_original_helpers=copied, source_sha256=adapter.SOURCE,
        native_sha256=cold["native_sha256"], native_executed=False, Torch_executed=False,
        prior_numerical_PASS_transferred=False)
    common.save(output / "preparation.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "binary", "build-report", "basis-restored", "actual", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--build-binding", type=Path)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("use the original isolated unoptimized -I -S -B preparation")
    result = prepare(args.repository, args.binary, args.build_report, args.basis_restored,
                     args.actual, args.output, args.build_binding)
    print(json.dumps({key: result[key] for key in ("status", "source", "cases", "source_sha256",
                                                  "native_sha256")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
