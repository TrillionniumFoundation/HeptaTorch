#!/usr/bin/env python3
"""Bind fresh private references to complete native/replay records; start no process."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    spec = importlib.util.spec_from_file_location("triidx_ci_native_predicates", HERE / "native.py")
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    need, identity = native.s.need, native.reader.identity
    evidence, app = args.evidence.resolve(strict=True), args.application.resolve(strict=True)
    inputs = {}
    def read(path):
        path = Path(path).resolve(strict=True)
        inputs[str(path)] = identity(path)
        return json.loads(path.read_text())
    def bind(path, expected):
        actual = identity(path)
        need(all(actual[k] == expected[k] for k in ("bytes", "sha256")), "complete original file: " + str(path))
        inputs[str(Path(path).resolve())] = actual
    def inventory(directory, replay_dir, result):
        path = replay_dir / "input-inventory.json"
        rows = read(path)
        need(inputs[str(path)]["sha256"] == result["input_inventory_sha256"]
             and len(rows) == result["complete_files_read"], "complete raw-reader inventory")
        names = {row["path"] for row in rows}
        actual = set()
        for item in directory.rglob("*"):
            need(not item.is_symlink(), "ordinary complete original evidence")
            if item.is_file():
                actual.add(item.relative_to(directory).as_posix())
        need(len(names) == len(rows) and names == actual, "exact original evidence file census")
        for row in rows:
            path = (directory / row["path"]).resolve(strict=True)
            need(path.is_relative_to(directory), "bounded original evidence path")
            bind(path, row)
    build = native.bind(app / "native-first/heptatorch", app / "native-first/build.json")
    after = read(evidence / "build-after.json")
    need(after["status"] == "PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK"
         and after["source_sha256"] == build["source_sha256"]
         and after["native_sha256"] == build["native_sha256"]
         and after["source_inverse_regenerated"] and after["original_reports_modified"] is False
         and after["parent_mode"] == "reconstructed_and_cold_built_2305"
         and after["counts"] == dict(native_products=266, native_processes=86, coordinator_processes=5),
         "complete default-history paired indices build and current source inverse")
    need(after["parent_result"]["status"] == "PASS_COMPLETE_TRIANGLE_CAPTURED_BUILD_RECORD_RECHECK",
         "complete historical parent source/build recheck")
    for path, expected in after["inputs"].items():
        bind(path, expected)
    reference_rows, reference = native.reader.read(evidence / "indices-reference", native.cases.cases())
    reference_report = read(evidence / "indices-reference/report.json")
    actual = read(evidence / "indices-native/report.json")
    replay = read(evidence / "indices-replay/report.json")
    need(actual["status"] == "PASS_NATIVE_TRIANGLE_INDICES_DECLARED_POPULATION"
         and actual["native_executed"] is True and actual["actual_torch_comparison"] is True
         and actual["reference"] == reference and actual["build"] == build,
         "new image actually compared with the complete fresh reference")
    counts = dict(cases=1368, successes=1356, argument_refusals=12,
                  actual_reference_cases=1318, mathematical_boundary_cases=50,
                  frames=8334, owner_observations=9723, rollback_frames=1420)
    need(all(actual[k] == v for k, v in counts.items()), "complete native population and observations")
    need(len(reference_rows) == 1318 and replay["status"] == "PASS_COMPLETE_TRIANGLE_INDICES_RAW_REPLAY"
         and replay["build"] == build and replay["complete_owner_bytes_read"] == 6762007344,
         "complete original transport and Owner replay")
    need(all(replay[k] == counts[k] for k in ("cases", "actual_reference_cases", "mathematical_boundary_cases",
                                            "frames", "owner_observations", "rollback_frames")),
         "all replayed population counts")
    need(identity(evidence / "indices-native/report.json")["sha256"] == replay["original_report_sha256"],
         "pure reader used this exact original native report")
    inventory(evidence / "indices-native", evidence / "indices-replay", replay)
    resources = read(evidence / "resource-native/report.json")
    resource_replay = read(evidence / "resource-replay/report.json")
    resource_counts = dict(actual_allocation_failures=6, successful_prefix_rollbacks=2,
                           mutating_prefix_rollbacks=2, same_process_recoveries=2, stale_handle_refusals=2)
    need(resources["status"] == "PASS_NATIVE_TRIANGLE_INDICES_ALLOCATION_RECOVERY"
         and resource_replay["status"] == "PASS_COMPLETE_TRIANGLE_INDICES_RESOURCE_REPLAY"
         and resources["build"] == resource_replay["build"] == build
         and resources["counts"] == resource_replay["counts"] == resource_counts
         and resources["cases"] == resource_replay["cases"] == 2
         and resources["actual_child_address_limit_bytes"] == 20971520
         and resources["native_executed"] is True
         and resource_replay["native_executed"] is False,
         "both original native allocation/recovery sessions and pure replay")
    need(identity(evidence / "resource-native/report.json")["sha256"] == resource_replay["original_report_sha256"],
         "resource pure reader bound the original native report")
    inventory(evidence / "resource-native", evidence / "resource-replay", resource_replay)
    control = read(evidence / "resource-counts-control/report.json")
    need(control["status"] == "PASS_CHANGED_COUNT_REJECTED" and control["exit_code"] != 0
         and control["original_value"] == 6 and control["changed_value"] == 5
         and control["original_evidence_unchanged"] and control["native_executed"] is False,
         "changed resource summary count refused by the complete pure reader")
    bind(evidence / "resource-native/report.json", control["original_report"])
    bind(HERE / "resources.py", control["verifier"])
    bind(HERE / "counts_control.py", control["controller"])

    # Retain the independently rechecked parent inputs as well as this successor.
    parent_after = after["parent_result"]
    need(parent_after["source_sha256"] == "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572"
         and parent_after["native_sha256"] == "58478b2688ca0da187cd27c4539fe87021173aae0ad96ffc0066b61cd78c9521"
         and parent_after["all_original_bound_inputs_streams_products_rechecked"]
         and parent_after["complete_parent_and_triangle_inverses_regenerated"]
         and parent_after["original_reports_modified"] is False,
         "the complete original 2305 parent is independently rebound")
    for path, expected in parent_after["complete_file_inventory"].items():
        bind(path, expected)
    for key in ("frames", "owner_observations", "rollback_frames"):
        need(resources[key] == resource_replay[key], "all original resource observation counts: " + key)
    need(resource_replay["torch_executed"] is False and resources["torch_executed"] is False,
         "allocation controls claim native observations without a numerical Torch oracle")
    for name in ("stdout", "stderr"):
        bind(evidence / "resource-counts-control" / (name + ".bin"), control[name])
    bind(evidence / "resource-counts-control/mutated-copy/report.json", control["mutated_report"])

    # This is only an actual reference collection for a separate AD successor.
    # No AD native result is attributed to the 2313 coordinate-factory image.
    def module(path, name):
        spec = importlib.util.spec_from_file_location(name, path)
        result = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(result)
        return result
    ad_dir = HERE.parent / "rankn_triangle_autograd_v1"
    ad_cases = module(ad_dir / "cases.py", "indices_ci_ad_input_population")
    ad_reader = module(ad_dir / "reference_rows.py", "indices_ci_actual_ad_reference_reader")
    ad_recipes = ad_cases.cases()
    need(len(ad_recipes) == 906, "complete separately named AD reference population")
    ad_rows, ad_reference = ad_reader.read(evidence / "autograd-reference", ad_recipes)
    ad_report = read(evidence / "autograd-reference/report.json")
    need(read(evidence / "autograd-reference-read.json") == ad_reference,
         "the retained independent reference-reader result is exactly reproducible")
    need(len(ad_rows) == ad_report["cases"] == 906
         and ad_reference["status"] == "PASS_COMPLETE_ACTUAL_TORCH_TRIANGLE_AUTOGRAD_REFERENCE_READBACK"
         and ad_reference["actual_torch_executed_by_reader"] is False
         and ad_reference["native_executed_by_reader"] is False,
         "every actual AD observation was read without starting another process")

    references = []
    for label, report, provenance in (("indices-reference", reference_report, reference),
                                       ("autograd-reference", ad_report, ad_reference)):
        directory = evidence / label
        bind(directory / "report.json", provenance["reference_report"])
        bind(directory / "cases.jsonl.gz", report["observations"])
        for name, expected in report["artifacts"].items():
            path = (directory / name).resolve(strict=True)
            need(path.is_relative_to(directory), "retained reference artifact stays in its directory")
            bind(path, expected)
        for relative, expected in report["sources_before"].items():
            source = (native.ROOT / relative).resolve(strict=True)
            need(source.is_relative_to(native.ROOT), "retained producer stays in the source repository")
            bind(source, expected)
            need(report["sources_after"][relative] == expected, "unchanged complete reference producer")
        process = report["process"]
        references.append(dict(label=label, cases=report["cases"],
            population_sha256=report["population_sha256"],
            executable=process["executable"], prefix=process["prefix"],
            python=process["python"], report=identity(directory / "report.json"),
            observations=report["observations"]))

    private_before = read(evidence / "private-environment-before.json")
    private_after = read(evidence / "private-environment-after.json")
    need(private_before == private_after, "entire original private-environment report unchanged")
    expected_private = dict(status="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
        all_private_inodes_unique=True, all_regular_files=True, all_single_link=True,
        complete_wheel_member_bytes_and_modes_verified=True,
        original_immutable_member_and_installed_mode_predicates_used=True,
        public_installation_not_reused=True, wheel_members=12567)
    need(all(private_after.get(key) == value for key, value in expected_private.items()),
         "complete independent private CPython installation custody")
    manifest = evidence / "private-copy-manifest.json"
    manifest_identity = identity(manifest)
    need(manifest_identity["sha256"] == private_after["copied_manifest_sha256"],
         "the complete original private-copy manifest is bound to both supervisors")
    bind(manifest, manifest_identity)
    dependencies_before = read(evidence / "private-dependencies-before.json")
    dependencies_after = read(evidence / "private-dependencies-after.json")
    need(dependencies_before == dependencies_after,
         "all complete original dependency and actual-import identities unchanged")
    expected_dependencies = dict(status="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT",
        reference_import_executed=True, torch_git_commit="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
        torch_version="2.15.0+cpu", torch_numpy_interoperability=True)
    need(all(dependencies_after.get(key) == value for key, value in expected_dependencies.items()),
         "complete dependencies and an actual import in the original private interpreter")
    plan = evidence / "complete-reference-dependencies.json"
    plan_identity = identity(plan)
    need(plan_identity["sha256"] == dependencies_after["plan_sha256"],
         "the entire original dependency plan is bound to both import supervisors")
    bind(plan, plan_identity)
    need(len(references) == 2 and all(
        item["executable"] == private_after["python"] and item["prefix"] == private_after["prefix"]
        for item in references), "both complete actual references used this same private interpreter")
    need(references[0]["python"] == references[1]["python"],
         "both actual processes observed the same complete private Python executable bytes")
    bind(HERE / "ci_qualification.py", identity(HERE / "ci_qualification.py"))
    for path, expected in inputs.items():
        need(identity(path) == expected, "complete qualification input unchanged after all reads: " + path)
    result = dict(schema="heptatorch.triangle-indices.complete-ci-qualification.v1",
        status="PASS_COMPLETE_PRIVATE_TRIANGLE_INDICES_NATIVE_REPLAY_AND_AD_REFERENCE",
        build=build, build_recheck=dict(status=after["status"], counts=after["counts"],
            parent_mode=after["parent_mode"], parent_status=parent_after["status"],
            parent_counts=parent_after["counts"]),
        indices=dict(native_status=actual["status"], replay_status=replay["status"], **counts,
            complete_files_read=replay["complete_files_read"],
            complete_owner_bytes_read=replay["complete_owner_bytes_read"]),
        resource=dict(native_status=resources["status"], replay_status=resource_replay["status"],
            cases=2, counts=resource_counts, counts_control=control["status"],
            complete_files_read=resource_replay["complete_files_read"],
            complete_owner_bytes_read=resource_replay["complete_owner_bytes_read"]),
        autograd_reference=dict(status=ad_report["status"], reader_status=ad_reference["status"],
            cases=906, population_sha256=ad_report["population_sha256"], counts=ad_report["counts"],
            actual_torch_executed=True, native_executed=False, native_ad_qualified=False),
        private_reference=dict(installation_files=private_after["installation_files"],
            wheel_members=private_after["wheel_members"], dependency_wheels=dependencies_after["wheels"],
            copied_manifest=manifest_identity, dependency_plan=plan_identity, references=references),
        original_reports_modified=False, all_complete_inputs_unchanged=True,
        complete_files_bound=len(inputs), inputs=inputs,
        actual_native_execution_in_this_reader=False, torch_execution_in_this_reader=False,
        full_original_regression_executed=False, native_autograd_qualified=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key:value for key,value in result.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
