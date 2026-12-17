#!/usr/bin/env python3
"""Execute the entire original resource7 gate and complete captured-Owner reader on exact2662."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry
base, image = entry.base, entry.image
PROCESS = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def save(path, value):
    with Path(path).open("xb") as stream:
        stream.write(image.json_bytes(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "original-repository", "producer-repository", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    producer_repository = args.producer_repository.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    out = args.output.resolve()
    base.need(not out.is_relative_to(original) and not out.is_relative_to(producer_repository)
        and not out.is_relative_to(build_report.parent) and not out.is_relative_to(HERE),
        "fresh evidence outside all frozen sources and build products")
    out.mkdir(parents=True, exist_ok=False)
    for name in ("producers", "derivations", "processes"):
        (out / name).mkdir()
    report = dict(schema="heptatorch.exact2662.original-resource7.actual-suite.v1", status="FAIL_INCOMPLETE",
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, actual_functions=2662, actual_units=51,
        accepted_parent_mode=image.MODE, native_executed=False, Torch_executed=False,
        previous_PASS_transferred=False, original_reports_modified=False,
        original_numeric_owner_resource_threshold_or_population_predicates_modified=False,
        all35_qualified=False, default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    source_path = producer_repository / entry.PACKAGE / "source.py"
    source = base.module(entry.derive("source", producer_repository)[0], source_path,
        "resource7_source_custody_before_native", dict(EXPLICIT_ORIGINAL2019_SOURCE_PATHS=producer_repository / entry.PATHS))
    inputs, stages = source.Inputs(), []
    before = None
    code = 1
    try:
        space = shutil.disk_usage(out)
        base.need(space.free >= 1 << 30, "at least1GiB free before the bounded original7 resource run")
        report["free_disk_bytes_before"] = space.free
        report["estimated_additional_disk_budget_bytes"] = 512 << 20
        original_inverse = source.verify(inputs, original)
        save(out / "original800-to2019-producer-inverses.json", original_inverse)
        inputs.bind(out / "original800-to2019-producer-inverses.json")
        producers = {}

        def producer(path, name, pin=None):
            path = Path(path).resolve(strict=True)
            raw = inputs.bind(path, pin)
            producers[str(path)] = base.identity(raw)
            destination = out / "producers" / name
            destination.write_bytes(raw)
            base.need(inputs.bind(destination) == raw, "complete byte-identical executed producer snapshot")

        for name in entry.SOURCE_GUARD.verify(HERE)["files"]:
         producer(HERE/name,'common2662-resource7-'+name.replace("/","__"))
        for dependency in entry.SOURCE_GUARD.dependencies(HERE):
         producer(Path(dependency),"complete-dependency-"+base.sha(str(dependency).encode()))
        producer(entry.IMAGE_PATH, "exact2662-image.py", entry.IMAGE_SHA)
        producer(image.BASE_PATH, "frozen2322-profile.py", image.BASE_SHA)
        for name, pin in entry.PINS.items():
            producer(producer_repository / entry.PACKAGE / name, "fixed2019-" + name, pin)
        producer(producer_repository / entry.PATHS, "fixed2019-source-paths.py", entry.PATHS_SHA)
        process_path = original / "tests/current_runtime_process.py"
        producer(process_path, "original-process-supervisor.py", PROCESS)
        process = base.module(inputs.bind(process_path, PROCESS), process_path, "resource7_original_process_supervisor")

        def run(label, command, timeout):
            directory = out / "processes" / label
            directory.mkdir()
            command = [str(value) for value in command]
            save(directory / "request.json", dict(argv=command, cwd=str(original), timeout_seconds=timeout))
            receipt = process.execute(command, directory, timeout, cwd=original)
            save(directory / "process.json", receipt)
            stages.append(dict(stage=label, receipt=receipt))
            base.need(json.loads(inputs.bind(directory / "runner.json")) == receipt
                and json.loads(inputs.bind(directory / "process.json")) == receipt, "whole original process receipt join")
            inputs.bind(directory / "request.json")
            for stream in ("stdout", "stderr"):
                raw = inputs.bind(directory / ("runner." + stream), receipt[stream + "_sha256"])
                base.need(len(raw) == receipt[stream + "_bytes"], "complete original process stream")
            base.need(receipt["started"] is True and receipt["exit_code"] == 0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                and not receipt.get("timed_out") and not receipt.get("execution_error")
                and not receipt.get("error") and receipt["cleanup_errors"] == []
                and receipt["running_descendants_after_cleanup"] == [], "complete original process exit and EOF: " + label)

        flags = [sys.executable, "-I", "-S", "-B"]
        checker=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/check_build.py')
        inputs.bind(checker)
        recheck = flags + [checker, "--build-report", build_report,
            "--source-sha256", image.SOURCE, "--native-sha256", image.IMAGE]
        before_path = out / "complete-build-before.json"
        run("complete-build-before", recheck + ["--output", before_path], 2400)
        before = json.loads(inputs.bind(before_path))
        build_contract = image.validate(before, build_report, inputs.bind)
        top = json.loads(inputs.bind(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        derivations = {}
        for name, raw in entry.planned(producer_repository).items():
            path = out / "derivations" / name
            path.write_bytes(raw)
            producers[str(path)] = base.identity(inputs.bind(path))
            derivations[name] = dict(path=str(path), **base.identity(raw))
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
            original_repository=str(original), resource2019_producer_repository=str(producer_repository),
            build_directory=str(build), derivations_directory=str(out / "derivations"),
            producers=producers, executed_derivations=derivations,
            paired_build_report=dict(path=str(build_report), **base.identity(inputs.bind(build_report))),
            complete_build_recheck=dict(path=str(before_path), **base.identity(inputs.bind(before_path))))
        config_path = out / "config.json"
        save(config_path, config)
        inputs.bind(config_path)
        admission, profile, source, resource, adapter, coordinator, qualifier = entry.install(config_path)
        profile.admit_build(build, inputs.bind)
        unused, inverse = profile.restore_800(inputs.bind(build / "runtime.hepta", image.SOURCE), inputs.bind)
        save(out / "complete2662-original800-source-inverse.json", inverse)
        inputs.bind(out / "complete2662-original800-source-inverse.json")
        route = resource.paths_module(inputs.bind).prove(inputs.bind(build / "runtime.hepta", image.SOURCE), inputs.bind, original)
        save(out / "actual2662-source-path-proof.json", route)
        inputs.bind(out / "actual2662-source-path-proof.json")
        build_sha = base.sha(inputs.bind(build / "build.json"))
        run("native", flags + [HERE / "entry.py", "--admission-config", config_path, "--stage", "coordinator",
            "--repository", original, "--build-directory", build, "--expected-build-sha256", build_sha,
            "--output", out / "native"], 5400)
        original_report = json.loads(inputs.bind(out / "native/report.json"))
        population = qualifier.qualify_resource7(original_report, build_sha, out / "native", inputs)
        base.need(population["cases"] == population["native_sessions"] == 7
            and population["worker_sessions"] == population["allocation_controls"] == 3,
            "all original seven recipes and three actual OOM recoveries")
        report["native_executed"] = original_report["native_executed"]
        run("pure", flags + [HERE / "read.py", "--admission-config", config_path,
            "--native-directory", out / "native", "--output", out / "pure"], 10800)
        replay_raw = inputs.bind(out / "pure/report.json")
        replay = json.loads(replay_raw)
        base.need(replay["status"] == "PASS_ALL_CAPTURED_ORIGINAL_RESOURCE7_OWNERS_AND_WIRE_BYTES"
            and replay["original_qualifier_result"] == population and replay["native_executed"] is False
            and replay["Torch_executed"] is False and replay["all_original_files_and_modes_unchanged"] is True,
            "independent complete captured-Owner and original final-qualifier replay")
        after_path = out / "complete-build-after.json"
        run("complete-build-after", recheck + ["--output", after_path], 2400)
        after = json.loads(inputs.bind(after_path))
        image.validate(after, build_report, inputs.bind)
        base.need(after == before, "all whole cold-build source, ELF, products, processes and input bytes remain identical")
        report.update(status="PASS_FULL_ORIGINAL_RESOURCE7_AND_COMPLETE_CAPTURED_OWNER_REPLAY_ON_EXACT2662",
            native_executed=True, original_qualifier_result=population,
            original_report=dict(path=str(out / "native/report.json"), **base.identity(inputs.bind(out / "native/report.json"))),
            pure_report=dict(path=str(out / "pure/report.json"), **base.identity(replay_raw)),
            complete_owner_files=replay["complete_owner_files"], complete_owner_logical_bytes=replay["complete_owner_logical_bytes"],
            complete_snapshots=replay["complete_snapshots"], rollback_pairs=replay["rollback_pairs"],
            negative_snapshots=replay["negative_snapshots"], complete_frames=replay["complete_frames"],
            pure_scope=replay["scope"], every_native_frame_has_both_Owner_endpoints=False,
            complete_build_before_after_equal=True, complete_build_contract=build_contract,
            all_inputs_unchanged=True, checked_inputs=inputs.recheck())
        code = 0
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        native_report = out / "native/report.json"
        if native_report.exists():
            report["native_executed"] = json.loads(native_report.read_bytes()).get("native_executed")
        report["partial_inputs"] = inputs.files
    report["processes"] = stages
    save(out / "report.json", report)
    print(json.dumps({k: v for k, v in report.items() if not isinstance(v, (dict, list)) and k != "traceback"}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
