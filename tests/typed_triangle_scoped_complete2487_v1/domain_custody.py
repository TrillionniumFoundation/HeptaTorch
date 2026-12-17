#!/usr/bin/env python3
"""Bind all eight auxiliary raw16 lifetimes to the complete unchanged private interpreter."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    reader = module(HERE / "domain_reference_rows.py", "typed_triangle3104_custody_reader")
    fixtures = module(HERE / "domain_cases.py", "typed_triangle3104_custody_cases")
    need, identity = reader.need, reader.identity
    evidence = args.evidence.resolve(strict=True)
    reference = (args.reference or evidence / "domain-reference/observed").resolve(strict=True)
    inputs = {}

    def read(path):
        path = Path(path).resolve(strict=True)
        inputs[str(path)] = identity(path)
        return json.loads(path.read_text())

    def bind(path, expected):
        path = Path(path).resolve(strict=True)
        actual = identity(path)
        need(all(actual[key] == expected[key] for key in ("bytes", "sha256")),
             "complete original file: " + str(path))
        inputs[str(path)] = actual

    recipes = fixtures.cases()
    rows, provenance = reader.read(reference, recipes)
    report = read(reference / "report.json")
    need(len(rows) == len(recipes) == report["cases"] == 8
         and report["status"] == "PASS_ACTUAL_PINNED_TORCH_TYPED_NONCONTIGUOUS8_REFERENCE"
         and report["actual_torch_executed"] is True and report["native_executed"] is False,
         "complete actual reference population without native execution")
    need(provenance["status"] == "PASS_COMPLETE_ACTUAL_TORCH_TYPED_NONCONTIGUOUS8_REFERENCE_READBACK"
         and provenance["actual_torch_executed_by_reader"] is False
         and provenance["native_executed_by_reader"] is False,
         "complete pure reference reader")
    expected_counts = dict(success=8, error=0, backward_success=48, backward_error=0)
    need(report["counts"] == provenance["counts"] == expected_counts,
         "all original actual triangular outcomes")
    need(read(reference.parent / "readback.json") == provenance,
         "retained complete reader result is exactly reproducible")
    totals = fixtures.coverage(recipes)
    need(totals["cases"] == totals["native_sessions"] == 8
         and totals["original_inputs"] == totals["companion_inputs"] == 4
         and totals["ranks"] == [5,64] and totals["dtypes"] == [5,6]
         and totals["original_command_inputs"] == 24
         and totals["original_supported_forward_requests"] == totals["companion_supported_forward_requests"] == 8
         and totals["original_refused_requests"] == totals["companion_refused_requests"] == 16
         and totals["backward_calls"] == 48
         and totals["actual_lifetime_phases"] == provenance["lifetime_phases"] == 128
         and len(provenance["complete_first_binding_comparisons"]) == 8
         and [(value["index"],value["category"],value["proof"]["rejected"])
              for value in provenance["observed_corruption_controls"]] ==
             [(0,"original",12),(4,"nonuniform-companion",12)]
         and totals == provenance["coverage"] == report["coverage"]
         and fixtures.digest(recipes) == report["population_sha256"],
         "all original and nonuniform inputs, actual values, dense strides and complete sixteen-phase lifetimes")
    need(identity(HERE.parent / "typed_triangle60011_v2/reference_admission.py")["sha256"] == "b5fa0c40d973926c880dc520c8f8f5c67d875a81031e96393f4957114eaef8de",
         "complete current reference process admission")
    admission = module(HERE.parent / "typed_triangle60011_v2/reference_admission.py", "typed_triangle3104_complete_reference_custody")
    collection = read(reference.parent / "report.json")
    execution = reference.parent / "execution"
    receipt = read(execution / "runner.json")
    process_inputs = admission.Inputs()
    admission.completed(receipt, execution, process_inputs)
    need(collection["status"] == "PASS_FRESH_PRIVATE_ACTUAL_TYPED_NONCONTIGUOUS8_REFERENCE"
         and collection["cases"] == len(rows)
         and collection["counts"] == expected_counts
         and collection["reference_report"] == identity(reference / "report.json")
         and collection["reference_readback"] == identity(reference.parent / "readback.json")
         and collection["process"] == identity(execution / "runner.json")
         and collection["actual_process_pid"] == report["process"]["pid"] == receipt["pid"]
         and collection["argv"] == report["process"]["argv"] == receipt["argv"],
         "entire original reference belongs to the actual fresh supervised process")
    for path, expected in collection["complete_inputs"].items():
        bind(path, expected)
    for path, expected in process_inputs.recheck().items():
        bind(path, expected)
    need(collection["actual_torch_executed_by_full_derived_producer"] is True
         and collection["native_executed"] is False
         and collection["all_inputs_unchanged"] is True,
         "actual original producer and bounded collection scope")
    bind(reference / "report.json", provenance["reference_report"])
    bind(reference / "cases.jsonl.gz", report["observations"])
    for name, expected in report["artifacts"].items():
        path = (reference / name).resolve(strict=True)
        need(path.is_relative_to(reference), "bounded complete original reference artifact")
        bind(path, expected)
    for name, expected in report["sources_before"].items():
        path = (ROOT / name).resolve(strict=True)
        need(path.is_relative_to(ROOT) and report["sources_after"][name] == expected,
             "complete original producer remained unchanged")
        bind(path, expected)

    before = read(evidence / "private-environment-before.json")
    after = read(evidence / "private-environment-after.json")
    need(before == after, "entire original private installation report unchanged")
    expected_private = dict(status="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
        all_private_inodes_unique=True, all_regular_files=True, all_single_link=True,
        complete_wheel_member_bytes_and_modes_verified=True,
        original_immutable_member_and_installed_mode_predicates_used=True,
        public_installation_not_reused=True, wheel_members=12567,
        original_wheel_anchor_sha256="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0")
    need(all(after.get(key) == value for key, value in expected_private.items()),
         "complete independent private interpreter and official immutable wheel members")
    manifest_path = evidence / "private-copy-manifest.json"
    manifest = read(manifest_path)
    need(identity(manifest_path)["sha256"] == after["copied_manifest_sha256"],
         "entire original copied private installation manifest")
    dependencies_before = read(evidence / "private-dependencies-before.json")
    dependencies_after = read(evidence / "private-dependencies-after.json")
    need(dependencies_before == dependencies_after,
         "entire dependency and actual import reports unchanged")
    expected_dependencies = dict(status="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT",
        reference_import_executed=True, torch_git_commit="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
        torch_version="2.15.0+cpu", torch_numpy_interoperability=True, wheels=11)
    need(all(dependencies_after.get(key) == value for key, value in expected_dependencies.items()),
         "all dependencies and actual import in the private interpreter")
    plan_path = evidence / "complete-reference-dependencies.json"
    read(plan_path)
    need(identity(plan_path)["sha256"] == dependencies_after["plan_sha256"],
         "entire original complete dependency plan")
    process = report["process"]
    need(process["executable"] == after["python"] == dependencies_after["python"]
         and process["prefix"] == after["prefix"] == dependencies_after["prefix"],
         "actual collector and both supervisors used this same private interpreter")
    executable_relative = Path(process["executable"]).relative_to(process["prefix"]).as_posix()
    need(executable_relative == "bin/python3.12"
         and all(process["python"][key] == manifest[executable_relative][key]
                 for key in ("bytes", "sha256")),
         "actual collector executable bytes equal the complete copied private executable")
    need(all(after["wheel"][key] == report["wheel_before"][key] == report["wheel_after"][key]
             for key in ("bytes", "sha256")), "same complete original official wheel")
    bind(HERE / "domain_custody.py", identity(HERE / "domain_custody.py"))
    again, rebound = reader.read(reference, recipes)
    need(len(again) == len(rows) and rebound == provenance
         and all(left == right for left, right in zip(rows, again, strict=True)),
         "all complete streamed observations remain unchanged after custody binding")
    for path, expected in inputs.items():
        need(identity(path) == expected, "complete bound input unchanged after all reads: " + path)
    result = dict(schema="heptatorch.typed-triangle.complete2487-noncontiguous-reference-custody.v1",
        status="PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_NONCONTIGUOUS8_REFERENCE", cases=8,
        population_sha256=report["population_sha256"], counts=expected_counts, lifecycle=totals,
        actual_torch_collected_by_bound_producer=True,
        reference=provenance, process=process,
        private_reference=dict(installation_files=after["installation_files"],
            wheel_members=after["wheel_members"], dependency_wheels=dependencies_after["wheels"],
            copied_manifest=identity(manifest_path), dependency_plan=identity(plan_path)),
        all_complete_inputs_unchanged=True, original_reports_modified=False,
        complete_files_bound=len(inputs), inputs=inputs,
        actual_torch_executed_by_reader=False, native_executed_by_reader=False,
        native_lifecycle_qualified=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "cases", "counts", "lifecycle")}))


if __name__ == "__main__":
    main()
