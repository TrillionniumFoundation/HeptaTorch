#!/usr/bin/env python3
"""Recover the complete original Sum32 sources and references without native execution."""
import argparse
import ast
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile
import traceback

HERE = Path(__file__).resolve().parent
COMMON = Path('/data/heptatorch-26f138-original9-common2662-basis-v2/repository/tests/triangle_integrated_original35_v1')
import importlib.util
_guard_path=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_spec=importlib.util.spec_from_file_location('sum32_complete_current_source_guard',_guard_path)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
_image_path=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py')
_image_spec=importlib.util.spec_from_file_location('sum32_actual_common2662_complete_image',_image_path)
image=importlib.util.module_from_spec(_image_spec);sys.modules[_image_spec.name]=image;_image_spec.loader.exec_module(image)
admission = image.base

ORIGINAL_COMMIT = "44876618468875bd9620ac8d9dea3e4ad814e9d5"
WORKER = "7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca"
COORDINATOR = "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"
FIXTURES = "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"
REFERENCE = "c14e4b18f657429ad5dac5498c3abcae303b6a7e7550db7d15a3c9179bdcd728"
COMMON_PINS = {
    "admission.py": "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a",
    "ci_admission.py": "401b2fb82cf8ae0f2bacfad64bca26570781b975ff714ab159a65d20e10ff17f",
    "legacy76.py": "5f2c8929c541450e85afd91b2a769852125fdf1e7b58f2811e38ce71cf4e3357",
}


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def block(raw, name, parent=None):
    nodes = ast.parse(raw).body
    if parent is not None:
        matches = [node for node in nodes if isinstance(node, ast.ClassDef) and node.name == parent]
        admission.need(len(matches) == 1, "one complete original class")
        nodes = matches[0].body
    matches = [node for node in nodes if isinstance(node, ast.FunctionDef) and node.name == name]
    admission.need(len(matches) == 1, "one complete original function")
    node = matches[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def original_worker(repository, bind=admission.read):
    path = Path(repository) / "tests/current_runtime_legacy/sum32.py"
    return admission.module(bind(path, WORKER), path, "fixed_original_sum32_source_reader")


def derive_worker(repository, bind=admission.read):
    path = Path(repository) / "tests/current_runtime_legacy/sum32.py"
    raw = bind(path, WORKER)
    before = b'        helper = load(helper_path, "current_runtime_build_admission")'
    after = b'        helper = INTEGRATED_HELPER'
    body, proof = admission.edited(raw, [(before, after, 1,
        "select the complete default2662 build helper; all original Sum32 case/reference/Owner code stays unchanged")],
        allowed_functions={"main"})
    proof.update(schema="heptatorch.integrated2662.original-sum32.worker-inverse.v1",
        fixed_original_commit=ORIGINAL_COMMIT, cases=32, reference_events=626,
        source_or_numerical_predicates_modified=False, original_expected_values_modified=False,
        old_PASS_transferred=False, original_complete_SumCase_sha256=
            "191bdc7d1f69679912345ddca8efcf4e06bc1f29659ec7d65c1b349a17b68a54")
    return body, proof


def original_gate(repository, bind=admission.read):
    path = Path(repository) / "tests/qualify_current_runtime.py"
    raw = bind(path, COORDINATOR)
    selected = {name: block(raw, name) for name in ("require", "sha", "dump", "qualify_sum32")}
    selected["Fixtures.shared"] = block(raw, "shared", "Fixtures")
    constants = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("SHARED_ARCHIVE", "SHARED_ARCHIVE_SHA", "SHARED_MANIFEST_SHA", "SUM32_REFERENCE"):
                constants[name] = ast.literal_eval(node.value)
    admission.need(set(constants) == {"SHARED_ARCHIVE", "SHARED_ARCHIVE_SHA", "SHARED_MANIFEST_SHA", "SUM32_REFERENCE"}
                   and constants["SUM32_REFERENCE"] == REFERENCE, "exact original fixture/reference constants")
    body = b"\n\n".join(selected[name] for name in ("require", "sha", "dump", "qualify_sum32"))
    body += b"\n\nclass Fixtures:\n" + selected["Fixtures.shared"] + b"\n"
    scope = dict(ROOT=Path(repository).resolve(strict=True), IMAGE=image.IMAGE,
        hashlib=hashlib, io=io, json=json, Path=Path, PurePosixPath=PurePosixPath, tarfile=tarfile, **constants)
    module = admission.module(body, path, "integrated2662_original_sum32_fixture_and_final_gate", scope)
    for name in ("require", "sha", "dump", "qualify_sum32"):
        admission.need(block(body, name) == selected[name], "whole original final/fixture helper bytes")
    admission.need(block(body, "shared", "Fixtures") == selected["Fixtures.shared"], "whole original shared fixture method")
    proof = dict(schema="heptatorch.integrated2662.original-sum32.exact-fixture-final-functions.v1",
        original_module=admission.identity(raw), extracted_module=admission.identity(body),
        functions={name: admission.identity(value) for name, value in selected.items()},
        every_selected_function_byte_identical=True, original_expected_values_modified=False,
        explicit_execution_image=image.IMAGE, fixed_reference_sha256=REFERENCE,
        image_identity_bound_by_complete20_current_chain=True, numeric_qualification_inferred=False)
    return module, body, proof


def setup(config_path):
    for name, pin in COMMON_PINS.items():
        admission.read(COMMON / name, pin)
    legacy_path = COMMON / "legacy76.py"
    legacy_raw = admission.read(legacy_path, COMMON_PINS["legacy76.py"])
    legacy_body, legacy_inverse = admission.edited(legacy_raw, [
        (b"sys.path.insert(0, str(Path(__file__).resolve().parent))\nimport admission\n",
         b"admission = EXACT_CURRENT_COMMON_ADMISSION\n", 1,
         "select the unchanged full20 common2662 Profile before defining the complete original legacy helper")],
         allowed_functions=set())
    legacy = admission.module(legacy_body, legacy_path, "original_sum32_complete_legacy_build_helper",
                              dict(EXACT_CURRENT_COMMON_ADMISSION=image.install(config_path)))
    helper, profile = legacy.setup(config_path)
    profile.retain("sum32-complete-legacy-admission.py", legacy_body)
    profile.retain("sum32-complete-legacy-admission-inverse.json", (json.dumps(legacy_inverse,sort_keys=True,indent=2)+"\n").encode())
    body, inverse = derive_worker(profile.repository)
    profile.retain("sum32-original-worker.py", body)
    profile.retain("sum32-original-worker-inverse.json",
                   (json.dumps(inverse, sort_keys=True, indent=2) + "\n").encode())
    path = profile.repository / "tests/current_runtime_legacy/sum32.py"
    return admission.module(body, path, "integrated2662_original_sum32_worker",
                            dict(INTEGRATED_HELPER=helper)), profile


def prepare(repository, output):
    repository, output = Path(repository).resolve(strict=True), Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    driver = original_worker(repository)
    inputs = driver.Inputs()
    report = dict(schema="heptatorch.integrated2662.original-sum32.complete-preparation.v1",
        status="RUNNING", cases=32, reference_events=626, native_executed=False, Torch_executed=False,
        native_build_admitted=False, old_PASS_transferred=False, all35_groups_qualified=False,
        full_pytorch_rewrite_complete=False)
    try:
        inputs.bind(Path(__file__).resolve())
        for name, pin in COMMON_PINS.items():
            inputs.bind(COMMON / name, pin)
        inputs.bind(repository / "tests/current_runtime_legacy/sum32.py", WORKER)
        body, inverse = derive_worker(repository, inputs.bind)
        (output / "worker.py").write_bytes(body)
        dump(output / "worker-inverse.json", inverse)
        gate, retained, extraction = original_gate(repository, inputs.bind)
        (output / "original-fixture-final-functions.py").write_bytes(retained)
        dump(output / "original-fixture-final-functions.json", extraction)
        path = repository / "tests/current_runtime_fixtures.py"
        fixed = admission.module(inputs.bind(path, FIXTURES), path, "original_sum32_complete_fixture_restorer")
        baseline = fixed.restore_baseline(repository, output / "baseline", inputs)
        legacy = fixed.verify_legacy_sources(repository, baseline, inputs)
        dump(output / "legacy-source-inverse.json", legacy)
        fixtures = gate.Fixtures()
        fixtures.cache, fixtures.output, fixtures.inputs = {}, output, inputs
        shared = fixtures.shared()
        checks = output / "original-source-reference-admission"
        checks.mkdir()
        args = argparse.Namespace(original_source=shared / "original32-source",
            parent_source=shared / "parent-native32-source", reference_source=shared / "reference32-source",
            reference=shared / "reference32/actual.json")
        unused, reference_reader, unused_owner, unused_observer = driver.admit_sources(args, checks, inputs, 2662)
        reference, contract, reference_admission = driver.admit_reference(args, checks, inputs, reference_reader)
        admission.need(len(reference["rows"]) == len(contract["cases"]) == 32,
                       "all complete original actual-reference cases")
        admission.need(sum(len(row["events"]) for row in reference["rows"]) == 626,
                       "all complete original actual-reference events")
        errors = inputs.recheck()
        admission.need(not errors, "all preparation inputs, source packages and actual reference unchanged")
        report.update(status="PASS_COMPLETE_ORIGINAL_SUM32_PREPARATION_ONLY",
            shared_reference_files=113, shared_reference_payload_bytes=47548385,
            actual_reference=dict(path=str(args.reference), **admission.identity(inputs.bind(args.reference, REFERENCE))),
            whole_worker_inverse=inverse, exact_original_fixture_and_final_functions=extraction,
            original_reference_admission=reference_admission,
            complete_legacy_source_inverse=True, original_assertions_or_expected_values_modified=False,
            shared_directory=str(shared), all_inputs_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_PREPARATION", error=dict(type=type(error).__name__,
                      message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        report["inputs"] = inputs.rows
        dump(output / "report.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                   "isolated unoptimized Python")
    report = prepare(args.original_repository, args.output)
    print(json.dumps({name: report[name] for name in ("status", "cases", "reference_events",
                                                     "shared_reference_files", "native_executed")}))


if __name__ == "__main__":
    main()
