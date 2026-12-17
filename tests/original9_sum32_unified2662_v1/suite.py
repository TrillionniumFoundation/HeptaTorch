#!/usr/bin/env python3
"""Run the complete original Sum32 and both-Owner replay on a fresh common2662.

The original cases, actual reference, normalization, numerical predicates and
Owner predicates remain unchanged. Only the explicitly proved build admission
selects common2662. The fixed historical reference is reused; no new Torch run
or qualification transfer from a parent image is claimed.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import source

admission = source.admission
ci_admission = source.image

PROCESS = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
SOURCE_READER = 'eaf57144a3b3f3f651b3be7484b1cd1e4571aa944b049dc9287eda72b7b1c535'
WORKER = '148d668c264fb16566a0ff49426700bf95a8d5eeb6f3b541226581559c040d66'
READER = '60550e4d972fb78a7379daf7714eb831d8dff2243b66109bf226b94305fc140b'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "original-repository", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                   "isolated unoptimized Python, no site imports or bytecode writes")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    output = args.output.resolve()
    admission.need(not output.is_relative_to(original) and not output.is_relative_to(build_report.parent),
                   "new independent original Sum32 evidence")
    output.mkdir(parents=True, exist_ok=False)
    for name in ("producers", "processes", "derivations"):
        (output / name).mkdir()
    driver = source.original_worker(original)
    inputs = driver.Inputs()
    stages = []
    result = dict(schema="heptatorch.integrated2662.original-sum32.full-suite.v1", status="RUNNING",
        native_image_functions=2662, actual_torch_executed_this_run=False,
        fixed_original_commit=source.ORIGINAL_COMMIT,
        previous_native_PASS_transferred=False, original_cases_or_population_modified=False,
        original_expected_values_modified=False, original_comparison_predicates_modified=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False,
        full_pytorch_rewrite_complete=False)
    try:
        producers = {}
        pins = {"source.py": SOURCE_READER, "worker.py": WORKER, "read.py": READER}
        for name in source.SOURCE_GUARD.verify(HERE)["files"]:
            path = HERE / name
            raw = inputs.bind(path, pins.get(name))
            producers[str(path)] = admission.identity(raw)
            target = output / "producers" / name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
        for dependency in source.SOURCE_GUARD.dependencies(HERE):
            path=Path(dependency);raw=inputs.bind(path)
            producers[str(path)]=admission.identity(raw)
        for name, pin in source.COMMON_PINS.items():
            path = source.COMMON / name
            raw = inputs.bind(path, pin)
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / ("common-" + name)).write_bytes(raw)
        inputs.bind(original / "tests/current_runtime_legacy/sum32.py", source.WORKER)
        preparation = source.prepare(original, output / "preparation")
        inputs.bind(output / "preparation/report.json")
        for path, expected in preparation["inputs"].items():
            inputs.bind(path, expected["sha256"])
            admission.need(inputs.rows[str(Path(path).resolve())] == expected,
                           "complete original source/reference preparation input unchanged")
        shared = Path(preparation["shared_directory"]).resolve(strict=True)
        process_path = original / "tests/current_runtime_process.py"
        process = admission.module(inputs.bind(process_path, PROCESS), process_path,
                                   "original_sum32_complete_process_custody")

        def run(name, command, timeout):
            directory = output / "processes" / name
            directory.mkdir()
            command = [str(item) for item in command]
            source.dump(directory / "request.json", dict(command=command, cwd=str(original),
                        timeout_seconds=timeout, isolated_python=True))
            receipt = process.execute(command, directory, timeout, cwd=original)
            source.dump(directory / "process.json", receipt)
            stages.append(dict(name=name, receipt=receipt))
            admission.need(json.loads(inputs.bind(directory / "runner.json")) == receipt
                and json.loads(inputs.bind(directory / "process.json")) == receipt,
                "complete original supervisor receipt join: " + name)
            inputs.bind(directory / "request.json")
            for stream in ("stdout", "stderr"):
                raw = inputs.bind(directory / ("runner." + stream), receipt[stream + "_sha256"])
                admission.need(len(raw) == receipt[stream + "_bytes"], "complete coordinator stream: " + name)
            admission.need(receipt["started"] is True and receipt["exit_code"] == 0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == [],
                "complete original coordinator exit, EOF and cleanup: " + name)

        flags = [sys.executable, "-I", "-S", "-B"]
        rechecker = Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/check_build.py')
        inputs.bind(rechecker)
        before_path = output / "complete-build-before.json"
        run("complete-build-before", flags + [rechecker, "--build-report", build_report,
            "--source-sha256", source.image.SOURCE, "--native-sha256", source.image.IMAGE, "--output", before_path], 2400)
        before = json.loads(inputs.bind(before_path))
        contract = ci_admission.validate(before, build_report, inputs.bind)
        top = json.loads(inputs.bind(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        config = dict(schema=ci_admission.CONFIG_SCHEMA,
            image_admission=ci_admission.KIND, original_repository=str(original), build_directory=str(build),
            derivations_directory=str(output / "derivations"), producers=producers, original_profiles={},
            paired_build_report=dict(path=str(build_report), **admission.identity(inputs.bind(build_report))),
            complete_build_recheck=dict(path=str(before_path), **admission.identity(inputs.bind(before_path))))
        config_path = output / "config.json"
        source.dump(config_path, config)
        inputs.bind(config_path)
        build_sha = admission.sha(inputs.bind(build / "build.json"))
        run("native", flags + [HERE / "worker.py", "--admission-config", config_path,
            "--build-directory", build, "--expected-build-sha256", build_sha,
            "--original-source", shared / "original32-source",
            "--parent-source", shared / "parent-native32-source",
            "--reference-source", shared / "reference32-source",
            "--reference", shared / "reference32/actual.json",
            "--output", output / "native"], 10800)
        native_raw = inputs.bind(output / "native/report.json")
        native = json.loads(native_raw)
        gate, unused, final_proof = source.original_gate(original, inputs.bind)
        original_final = gate.qualify_sum32(native, build_sha)
        source.dump(output / "original-final-qualifier.json", dict(result=original_final, source=final_proof))
        inputs.bind(output / "original-final-qualifier.json")
        run("pure", flags + [HERE / "read.py", "--admission-config", config_path,
            "--native-directory", output / "native", "--execution-directory", output / "processes/native",
            "--preparation-directory", output / "preparation",
            "--expected-report-sha256", admission.sha(native_raw), "--output", output / "readback"], 10800)
        replay_raw = inputs.bind(output / "readback/report.json")
        replay = json.loads(replay_raw)
        admission.need(replay["status"] == "PASS_COMPLETE_ORIGINAL_SUM32_OWNER_REPLAY"
            and replay["counts"]["cases"] == 32 and replay["counts"]["events"] == 626
            and replay["counts"]["frames"] == native["frames"] == native["complete_frame_count"]
            and replay["counts"]["endpoint_checks"] == 2 * native["frames"]
            and replay["counts"]["original_owner_frame_predicates"] == native["frames"]
            and replay["all_original_owner_frame_predicates_reexecuted"] is True
            and replay["every_captured_endpoint_consumed"] is True
            and replay["complete_case_report_and_all_snapshot_fields_joined"] is True
            and replay["original_final_qualifier"] == original_final,
            "complete same-image original Sum32 native and all-Owner pure qualification")
        after_path = output / "complete-build-after.json"
        run("complete-build-after", flags + [rechecker, "--build-report", build_report,
            "--source-sha256", source.image.SOURCE, "--native-sha256", source.image.IMAGE, "--output", after_path], 2400)
        after = json.loads(inputs.bind(after_path))
        admission.need(after == before and ci_admission.validate(after, build_report, inputs.bind) == contract,
                       "entire default parent/build input census and all products unchanged after native and pure")
        errors = inputs.recheck()
        admission.need(not errors, "all complete suite producers, fixed references and process records unchanged")
        result.update(status="PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE_OWNER_REPLAY_ON_INTEGRATED2662",
            source_sha256=source.image.SOURCE, native_sha256=source.image.IMAGE,
            actual_cases=32, reference_events=626, native_frames=native["frames"],
            native_assertions=native["assertions"], current_complete20_admission=contract,
            original_final_qualifier=original_final,
            complete_build_before=dict(path=str(before_path), **admission.identity(inputs.bind(before_path))),
            complete_build_after=dict(path=str(after_path), **admission.identity(inputs.bind(after_path))),
            native_report=dict(path=str(output / "native/report.json"), **admission.identity(native_raw)),
            readback_report=dict(path=str(output / "readback/report.json"), **admission.identity(replay_raw)),
            owner_counts=replay["counts"], complete_native_files=replay["complete_native_files"],
            complete_native_bytes=replay["complete_native_bytes"],
            original_comparison_assertions_reexecuted_by_native=True,
            original_owner_frame_predicates_reexecuted_by_reader=True,
            original_final_qualifier_reexecuted_by_reader=True, both_complete_Owner_endpoints_per_frame=True,
            all_inputs_unchanged=True, input_recheck_errors=[])
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                                               traceback=traceback.format_exc()))
    result["processes"] = stages
    result["inputs"] = inputs.rows
    source.dump(output / "report.json", result)
    print(json.dumps({key: value for key, value in result.items()
        if key in ("status", "actual_cases", "reference_events", "native_frames", "owner_counts", "error")}))
    return 0 if result["status"] == "PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE_OWNER_REPLAY_ON_INTEGRATED2662" else 1


if __name__ == "__main__":
    raise SystemExit(main())
