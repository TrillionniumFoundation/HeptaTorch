#!/usr/bin/env python3
"""Execute the complete original10 gate and original pure reader on exact2662."""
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
PROCESS_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def save(path, value):
    with Path(path).open("xb") as stream:
        stream.write(image.json_bytes(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "original-repository", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    out = args.output.resolve()
    base.need(not out.is_relative_to(original) and not out.is_relative_to(build_report.parent)
        and not out.is_relative_to(HERE), "fresh evidence outside frozen inputs")
    out.mkdir(parents=True, exist_ok=False)
    for name in ("producers", "derivations", "processes"):
        (out / name).mkdir()
    binding_path = original / "tests/current_runtime_original35/binding.py"
    fixed = base.module(base.read(binding_path, entry.PINS["tests/current_runtime_original35/binding.py"]),
                        binding_path, "metadata10_original_input_custody")
    inputs, stages = fixed.Inputs(), []
    report = dict(schema="heptatorch.exact2662.original-metadata10.actual-suite.v1", status="FAIL_INCOMPLETE",
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, actual_functions=2662, actual_units=51,
        accepted_parent_mode=image.MODE, native_executed=False, Torch_executed=False,
        original_reports_modified=False, previous_PASS_transferred=False,
        original10_cases_numeric_owner_or_error_predicates_modified=False,
        all35_qualified=False, default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        free = shutil.disk_usage(out).free
        base.need(free >= 512 << 20, "at least512MiB free before bounded original10 gate")
        report["free_disk_bytes_before"] = free
        report["estimated_additional_disk_budget_bytes"] = 256 << 20
        producers = {}

        def producer(path, name, pin=None):
            path = Path(path).resolve(strict=True)
            raw = inputs.bind(path, pin)
            producers[str(path)] = base.identity(raw)
            copy = out / "producers" / name
            copy.write_bytes(raw)
            base.need(inputs.bind(copy) == raw, "complete fixed producer snapshot")

        for name in entry.SOURCE_GUARD.verify(HERE)["files"]:
         producer(HERE/name,'common2662-metadata10-'+name.replace("/","__"))
        for dependency in entry.SOURCE_GUARD.dependencies(HERE):
         producer(Path(dependency),"complete-dependency-"+base.sha(str(dependency).encode()))
        producer(entry.CAT4_PATH, "frozen-cat4-entry.py", entry.CAT4_SHA)
        producer(entry.IMAGE_PATH, "exact2662-image.py", entry.IMAGE_SHA)
        producer(image.BASE_PATH, "frozen2322-profile.py", image.BASE_SHA)
        for relative, pin in entry.PINS.items():
            producer(original / relative, "original-" + relative.replace("/", "__"), pin)
        producer(original / "tests/current_runtime_process.py", "original-process-supervisor.py", PROCESS_SHA)
        process = base.module(inputs.bind(original / "tests/current_runtime_process.py", PROCESS_SHA),
            original / "tests/current_runtime_process.py", "metadata10_original_process_supervisor")

        def run(label, command, timeout):
            directory = out / "processes" / label
            directory.mkdir()
            command = [str(value) for value in command]
            save(directory / "request.json", dict(argv=command, cwd=str(original), timeout_seconds=timeout))
            receipt = process.execute(command, directory, timeout, cwd=original)
            save(directory / "process.json", receipt)
            stages.append(dict(stage=label, receipt=receipt))
            base.need(json.loads(inputs.bind(directory / "runner.json")) == receipt
                and json.loads(inputs.bind(directory / "process.json")) == receipt, "complete original process receipt join")
            inputs.bind(directory / "request.json")
            for stream in ("stdout", "stderr"):
                raw = inputs.bind(directory / ("runner." + stream), receipt[stream + "_sha256"])
                base.need(len(raw) == receipt[stream + "_bytes"], "complete original process streams")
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
        contract = image.validate(before, build_report, inputs.bind)
        top = json.loads(inputs.bind(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        derivations = {}
        for name, raw in entry.planned(original).items():
            path = out / "derivations" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            producers[str(path)] = base.identity(inputs.bind(path))
            derivations[name] = dict(path=str(path), **base.identity(raw))
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
            original_repository=str(original), build_directory=str(build),
            derivations_directory=str(out / "derivations"), producers=producers,
            executed_derivations=derivations,
            paired_build_report=dict(path=str(build_report), **base.identity(inputs.bind(build_report))),
            complete_build_recheck=dict(path=str(before_path), **base.identity(inputs.bind(before_path))))
        config_path = out / "config.json"
        save(config_path, config)
        inputs.bind(config_path)
        admission, profile, binding, native, qualifier = entry.install(config_path)
        profile.admit_build(build, inputs.bind)
        unused, inverse = profile.restore_800(inputs.bind(build / "runtime.hepta", image.SOURCE), inputs.bind)
        save(out / "complete2662-original800-source-inverse.json", inverse)
        inputs.bind(out / "complete2662-original800-source-inverse.json")
        build_sha = base.sha(inputs.bind(build / "build.json"))
        report["native_executed"] = None
        run("native", flags + [HERE / "entry.py", "--admission-config", config_path, "--stage", "native",
            "--repository", original, "--build-directory", build, "--expected-build-sha256", build_sha,
            "--output", out / "original"], 10800)
        actual_raw = inputs.bind(out / "original/report.json")
        actual = json.loads(actual_raw)
        population = qualifier.qualify_metadata10(actual, original, build, build_sha, out / "original", inputs, out / "processes/native")
        base.need(all(population[key] == value for key, value in dict(cases=10, native_sessions=10, native_EOF_observations=20).items()), "entire original Metadata10 population")
        report["native_executed"] = actual["native_executed"]
        run("pure", flags + [HERE / "read.py", "--admission-config", config_path,
            "--qualification-directory", out / "original",
            "--execution-directory", out / "processes/native", "--output", out / "pure"], 10800)
        replay_raw = inputs.bind(out / "pure/report.json")
        replay = json.loads(replay_raw)
        base.need(replay["status"] == "PASS_COMPLETE_ORIGINAL_METADATA10_RAW_NUMERICAL_AND_OWNER_READBACK_ON_EXACT2662"
            and replay["original_qualifier_result"] == population and replay["native_executed"] is False
            and replay["Torch_executed"] is False and replay["all_original_files_and_modes_unchanged"] is True,
            "complete original raw-frame and captured-Owner pure readback")
        after_path = out / "complete-build-after.json"
        run("complete-build-after", recheck + ["--output", after_path], 2400)
        after = json.loads(inputs.bind(after_path))
        image.validate(after, build_report, inputs.bind)
        base.need(before == after, "entire paired cold-build proof before and after unchanged")
        base.need(inputs.recheck() == [], "all original bound input bytes and modes unchanged")
        report.update(status="PASS_FULL_ORIGINAL_METADATA10_AND_COMPLETE_RAW_NUMERICAL_OWNER_READBACK_ON_EXACT2662",
            original_qualifier_result=population, original_report=base.identity(actual_raw),
            pure_report=base.identity(replay_raw), pure_scope=replay["pure_scope"],
            pure_complete_files_read=replay["complete_files_read"], pure_complete_file_bytes=replay["complete_file_bytes"],
            pure_complete_Owner_archives=replay["complete_captured_Owner_archives"],
            pure_complete_Owner_logical_bytes=replay["complete_captured_Owner_logical_bytes"],
            whole_build_proofs_before_and_after_equal=True, complete_build_contract=contract,
            complete_build_before=base.identity(inputs.bind(before_path)),
            complete_build_after=base.identity(inputs.bind(after_path)), actual_output_directory=str(out),
            original_repository=str(original), build_directory=str(build))
        code = 0
    except BaseException as error:
        report.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
    finally:
        original_report = out / "original/report.json"
        if original_report.is_file():
            try:
                observed = json.loads(original_report.read_bytes()).get("native_executed")
                report["native_executed"] = observed if type(observed) is bool else None
            except BaseException:
                report["native_executed"] = None
        try:
            base.need(inputs.recheck() == [], "all original bound input bytes and modes unchanged")
            report["all_inputs_unchanged"] = True
        except BaseException as error:
            report.update(status="FAIL", all_inputs_unchanged=False, input_error=repr(error))
            code = 1
        report["stages"] = stages
        report["inputs"] = inputs.records
        (out / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report.get(key) for key in ("status", "native_executed",
        "original_qualifier_result", "error")}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
