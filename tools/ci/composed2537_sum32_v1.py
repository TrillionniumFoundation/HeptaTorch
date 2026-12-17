#!/usr/bin/env python3
"""Run the frozen complete original Sum32 and two-endpoint replay on cold HIA2537."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "tests/rankn_extensions_legacy_v4"
RESOURCE = ROOT / "tests/rankn_extensions_legacy_sum32_resource_v1"
SOURCE = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"
NATIVE = "1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42"
REFERENCE = "c14e4b18f657429ad5dac5498c3abcae303b6a7e7550db7d15a3c9179bdcd728"
RESOURCE_PINS = {
    "run.py": "dbff273d0cfcf85227b33f275ae8bc1cd43689057d56b0f0af66e4b8741de526",
    "README.md": "2bed6399e7a8c6ad35aa0f417fe19da55da122714024c36b30a32ef40617fa0c",
    "frozen-package.json": "2519321aed72cc0d6eedfa272b767b1638beb406e4071222d704ccbd0faef2e2",
}
TRANSPORT_PINS = {
    "tools/ci/package_evidence_v1.py": "38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598",
    "tools/ci/split_evidence_v1.py": "ba1fa2e0b41956b5938aa587d9e8c856fd5fc43a7de7b306dec45a7894cd3299",
    "tools/ci/split_evidence16_v1.py": "65fc1522ef09324142dac86c7b18153626ca42825fb4350c68c8d8a16d29cfda",
}
FIXTURES = {
    "validation/current-runtime-baseline/complete.tar.xz": "7656fa9e918ed4ef73d29009da3cf6fb0840fe0b4d0775f3a37b7871ef25bde8",
    "validation/current-runtime-baseline/manifest.json": "e4ac41437792606e36524d85e1f2049c106527ffcbf8055cebf068c4f83547ca",
    "validation/current-runtime-references/complete.tar.xz": "3a29420768a1bf7808976f04cb3ce3e6091db55ff6ae7858879f1b7ff70b69ea",
    "validation/current-runtime-references/manifest.json": "666fa775586679cfd42606c95656ad261c8856332431931ed4b0fcfd8865057e",
    "continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json": "4050bf41236f33080d590d0b65bbf1359f9834d4001eb64883a62cbef2153efc",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
}
SELF_INPUTS = (
    "tools/ci/composed2537_sum32_v1.py",
    "tools/ci/composed2537_sum32_v1.md",
    ".github/workflows/hia-sum32-composed2537.yml",
    "tools/ci/package_evidence_v1.py",
    "tools/ci/split_evidence_v1.py",
    "tools/ci/split_evidence16_v1.py",
)
SUITE_STATUS = "PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE_OWNER_REPLAY_ON_EXTENSIONS2537"
STAGES = ("complete-build-before", "native", "pure", "complete-build-after")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "complete regular input: " + str(path))
    before = path.stat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    fields = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                          row.st_mtime_ns, row.st_ctime_ns)
    need(fields(before) == fields(after), "unchanged complete input: " + str(path))
    return dict(bytes=before.st_size, sha256=digest)


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    pending = path.with_name(path.name + ".tmp")
    pending.write_bytes(raw)
    pending.replace(path)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def bind_json(record, expected_path):
    path = Path(record["path"])
    need(path == expected_path and identity(path) == {k: record[k] for k in ("bytes", "sha256")},
         "complete declared report at its actual execution path: " + str(expected_path))
    return json.loads(path.read_bytes())


def complete_process(receipt, directory):
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
         and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == [],
         "complete original process: zero exit, both EOFs, empty stderr and no surviving child")
    need(json.loads((directory / "runner.json").read_bytes()) == receipt
         and json.loads((directory / "process.json").read_bytes()) == receipt,
         "the complete original saved process receipts agree")
    for name in ("stdout", "stderr"):
        need(identity(directory / ("runner." + name)) == dict(
            bytes=receipt[name + "_bytes"], sha256=receipt[name + "_sha256"]),
            "complete actual original process stream: " + name)


def frozen_inputs():
    for name, pin in RESOURCE_PINS.items():
        need(identity(RESOURCE / name)["sha256"] == pin, "frozen resource producer: " + name)
    need(sorted(p.name for p in RESOURCE.iterdir() if p.is_file()) == sorted(RESOURCE_PINS),
         "the exact three frozen resource package files")
    manifest = json.loads((RESOURCE / "frozen-package.json").read_bytes())
    frozen = manifest["files"]
    need(len(frozen) == 10 and {str(p.relative_to(ROOT)) for p in PACKAGE.iterdir() if p.is_file()}
         == set(frozen), "all and only the ten original frozen Sum32 producers")
    for name, pin in frozen.items():
        need(identity(ROOT / name) == {k: pin[k] for k in ("bytes", "sha256")},
             "whole frozen Sum32 producer: " + name)
    for name, pin in FIXTURES.items():
        need(identity(ROOT / name)["sha256"] == pin, "complete original fixed input: " + name)
    for name, pin in TRANSPORT_PINS.items():
        need(identity(ROOT / name)["sha256"] == pin, "complete frozen archive transport input: " + name)
    binding = load(PACKAGE / "binding.py", "hosted2537_sum32_frozen_binding")
    inputs = sorted(set(binding.source_paths()) | {RESOURCE / name for name in RESOURCE_PINS}
                    | {ROOT / name for name in (*FIXTURES, *SELF_INPUTS)})
    before = {str(path.relative_to(ROOT)): identity(path) for path in inputs}
    return binding, inputs, before, frozen


def plan(application, output, native, control, before, frozen):
    flags = [sys.executable, "-I", "-S", "-B"]
    build_report = application / "build.json"
    resource = [*flags, str(RESOURCE / "run.py"), "--repository", str(ROOT),
                "--build-report", str(build_report), "--output", str(native),
                "--control-directory", str(control), "--frozen-package", str(RESOURCE / "frozen-package.json")]
    stages = [
        dict(name="complete-source-check", timeout=300,
             argv=[*flags, str(PACKAGE / "check.py"), "--original-repository", str(ROOT),
                   "--build-report", str(build_report), "--output", str(output / "source-check")]),
        dict(name="resource-plan", timeout=300, argv=[*resource, "--plan"]),
        dict(name="complete-sum32", timeout=8400, argv=[*resource, "--execute"]),
    ]
    return dict(schema="heptatorch.composed2537.sum32-ci-plan.v1", stages=stages,
        application=str(application), output=str(output), native_directory=str(native),
        control_directory=str(control), application_currently_exists=application.is_dir(),
        source_sha256=SOURCE, native_sha256=NATIVE, fixed_reference_sha256=REFERENCE,
        frozen_sum32=frozen, frozen_resource=RESOURCE_PINS, source_inputs=before,
        cases=32, reference_events=626, source_and_build_qualification_by_plan=False,
        native_executed_by_plan=False, automatic_wait_or_start=False, previous_partial_cases_reused=False,
        resource_guards_relaxed=False, original_two_complete_owner_endpoints_per_frame=True)


def check_complete_result(application, native, control):
    build_report = application / "build.json"
    summary = json.loads((native / "report.json").read_bytes())
    need(summary["schema"] == "heptatorch.extensions2537.original-sum32.full-suite.v4"
         and summary["status"] == SUITE_STATUS and summary["actual_cases"] == 32
         and summary["reference_events"] == 626 and summary["source_sha256"] == SOURCE
         and summary["native_sha256"] == NATIVE and summary["all_inputs_unchanged"] is True
         and summary["input_recheck_errors"] == [] and summary["both_complete_Owner_endpoints_per_frame"] is True,
         "complete original32/626 with both-Owner replay on the exact image")
    need([row["name"] for row in summary["processes"]] == list(STAGES), "all four original phases in order")
    for row in summary["processes"]:
        complete_process(row["receipt"], native / "processes" / row["name"])
    before = bind_json(summary["complete_build_before"], native / "complete-build-before.json")
    after = bind_json(summary["complete_build_after"], native / "complete-build-after.json")
    need(before == after and before["schema"] == "heptatorch.extensions2537.complete-build-recheck.v1"
         and before["status"] == "PASS_COMPLETE_EXTENSIONS2537_BUILD_RECHECK"
         and before["source_sha256"] == SOURCE and before["native_sha256"] == NATIVE
         and before["functions"] == 2537 and before["units"] == 45
         and before["source_inverse_regenerated"] is True and before["all_inputs_unchanged"] is True
         and before["complete_files_rechecked"] == len(before["inputs"])
         and before["inputs"][str(build_report)] == identity(build_report),
         "identical complete before/after original eleven-stage build admissions")
    original = before["original2537_build"]
    need(original["complete_parent_inverse"] is True and len(original["added_functions"]) == 123
         and len(original["changed_original_functions"]) == 16
         and before["source_inverse"] == original["source_inverse_stages"]
         and len(before["source_inverse"]) == 11 and before["native_artifacts"]["units"] == 45
         and original["complete_native_artifacts"] == before["native_artifacts"],
         "complete current source inverse and all45 fresh original native units")
    actual = bind_json(summary["native_report"], native / "native/report.json")
    replay = bind_json(summary["readback_report"], native / "readback/report.json")
    source = load(PACKAGE / "source.py", "hosted2537_sum32_unchanged_source")
    gate, unused_body, gate_proof = source.original_gate(ROOT)
    qualified = gate.qualify_sum32(actual, identity(application / "native/build.json")["sha256"])
    need(qualified == summary["original_final_qualifier"] == replay["original_final_qualifier"],
         "the complete unchanged original final qualifier agrees with both executed phases")
    counts = replay["counts"]
    need(replay["schema"] == "heptatorch.extensions2537.original-sum32.complete-owner-replay.v4"
         and replay["status"] == "PASS_COMPLETE_ORIGINAL_SUM32_OWNER_REPLAY"
         and replay["source_sha256"] == SOURCE and replay["native_sha256"] == NATIVE
         and replay["original_report_sha256"] == summary["native_report"]["sha256"]
         and replay["all_inputs_unchanged"] is True and counts == summary["owner_counts"]
         and counts["cases"] == 32 and counts["events"] == 626
         and counts["frames"] == actual["frames"] == actual["complete_frame_count"] == summary["native_frames"]
         and counts["endpoint_checks"] == 2 * actual["frames"]
         and counts["original_owner_frame_predicates"] == actual["frames"]
         and replay["all_original_owner_frame_predicates_reexecuted"] is True
         and replay["every_captured_endpoint_consumed"] is True
         and replay["complete_case_report_and_all_snapshot_fields_joined"] is True,
         "all original numerical cases, full frame boundaries, Owner predicates and snapshots are joined")
    census = bind_json(replay["evidence_inventory"], native / "readback/native-files.json")
    need(replay["complete_native_files"] == summary["complete_native_files"] == len(census)
         and replay["complete_native_bytes"] == summary["complete_native_bytes"]
         == sum(row["bytes"] for row in census.values()), "the full pure-reader native evidence census")
    supervisor = json.loads((control / "sum32/report.json").read_bytes())
    need(supervisor["status"] == "PASS_UNCHANGED_COMPLETE_GROUP_AND_RESOURCE_GUARDS"
         and supervisor["exit_code"] == 0 and supervisor["source_files_unchanged"] is True
         and supervisor["resource_violation"] is None and supervisor["terminal_streams_complete"] is True
         and supervisor["process_tree"]["cleanup_errors"] == []
         and supervisor["process_tree"]["running_descendants_after_cleanup"] == [],
         "unchanged resource policy and complete actual owned-process cleanup")
    for name in ("stdout", "stderr"):
        need(identity(control / "sum32" / (name + ".bin")) == supervisor[name],
             "complete resource-supervisor stream: " + name)
    need(supervisor["native_execution_result"]["status"] == summary["status"]
         and supervisor["native_execution_result"]["actual_cases"] == 32
         and supervisor["native_execution_result"]["reference_events"] == 626,
         "resource supervisor observes this complete original32/626 result")
    return dict(actual_cases=32, fixed_reference_events=626, native_frames=actual["frames"],
                native_assertions=actual["assertions"], owner_counts=counts,
                complete_native_files=len(census), complete_native_bytes=replay["complete_native_bytes"],
                suite_report=identity(native / "report.json"),
                resource_report=identity(control / "sum32/report.json"),
                complete_build_before=summary["complete_build_before"],
                complete_build_after=summary["complete_build_after"],
                native_report=summary["native_report"], readback_report=summary["readback_report"],
                original_final_qualifier=qualified, original_qualifier_source=gate_proof,
                peak_observed_owned_rss_bytes=supervisor["peak_observed_owned_rss_bytes"],
                resource_minima=supervisor["minima"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("application", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated Python with original assertions enabled, no site or bytecode writes")
    application, output = args.application.absolute(), args.output.absolute()
    native = output.with_name(output.name + "-native")
    control = output.with_name(output.name + "-control")
    need(output.parent == ROOT.parent and output.name.startswith("legacy2537-sum32-")
         and not any(p.exists() for p in (output, native, control))
         and not application.is_relative_to(ROOT) and not output.is_relative_to(application)
         and not application.is_relative_to(output) and not native.is_relative_to(application)
         and not control.is_relative_to(application),
         "fresh sibling workspace execution roots required by the unchanged resource wrapper")
    if args.plan:
        unused_binding, unused_inputs, before, frozen = frozen_inputs()
        print(json.dumps(plan(application, output, native, control, before, frozen), indent=2, sort_keys=True))
        return 0
    output.mkdir(exist_ok=False)
    (output / "processes").mkdir()
    report = dict(schema="heptatorch.composed2537.sum32-ci.v1", status="RUNNING",
        source_sha256=SOURCE, native_sha256=NATIVE, fixed_reference_sha256=REFERENCE, processes=[],
        original_numerical_owner_or_rollback_predicates_modified=False, resource_guards_relaxed=False,
        actual_Torch_executed=False, previous_qualification_transferred=False, previous_partial_cases_reused=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        unused_binding, inputs, before, frozen = frozen_inputs()
        need(application.resolve(strict=True) == application, "existing complete cold application without a path alias")
        build_report = application / "build.json"
        build = json.loads(build_report.read_bytes())
        need(build["schema"] == "heptatorch.rankn-extensions.build.v6"
             and build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2537
             and build["units"] == 45 and build["all_bound_inputs_unchanged"] is True
             and build["parent_route"] == "reconstructed_chain2414",
             "fresh complete cold2537 application with reconstructed paired2414 ancestry")
        need(identity(application / "aggregate.hepta") == build["source"]
             and build["source"]["sha256"] == SOURCE
             and identity(application / "native/heptatorch") == build["native"]
             and build["native"]["sha256"] == NATIVE,
             "exact full HIA source and fresh linked image; full admission executes inside the frozen suite")
        request = plan(application, output, native, control, before, frozen)
        save(output / "plan.json", request)
        report["inputs"] = before
        for path in inputs:
            relative = path.relative_to(ROOT)
            target = output / "coordinator-producers" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            need(identity(target) == before[str(relative)], "retained complete coordinator input: " + str(relative))
        process = load(ROOT / "tests/current_runtime_process.py", "hosted2537_sum32_original_process")
        for stage in request["stages"]:
            directory = output / "processes" / stage["name"]
            directory.mkdir()
            save(directory / "request.json", stage)
            receipt = process.execute(stage["argv"], directory, stage["timeout"], cwd=ROOT)
            save(directory / "process.json", receipt)
            report["processes"].append(dict(name=stage["name"], receipt=receipt))
            save(output / "report.json", report)
            complete_process(receipt, directory)
        summary = check_complete_result(application, native, control)
        need({str(path.relative_to(ROOT)): identity(path) for path in inputs} == before,
             "all original fixtures, frozen producers, coordinator and transport sources unchanged")
        report.update(summary, status="PASS_COMPOSED2537_COMPLETE_SUM32_AND_TWO_ENDPOINT_OWNER_READBACK",
            native_executed=True, complete_original_owner_reader_executed=True,
            both_complete_owner_endpoints_per_frame=True, whole_build_read_before_and_after=True,
            all_inputs_unchanged=True)
    except BaseException:
        report.update(status="FAIL_COMPOSED2537_SUM32_RETAINED", traceback=traceback.format_exc())
    finally:
        save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "actual_cases", "native_frames", "traceback")
                      if key in report}, sort_keys=True))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
