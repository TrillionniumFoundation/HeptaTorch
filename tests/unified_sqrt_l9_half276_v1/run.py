#!/usr/bin/env python3
"""Run both complete original Half logical groups on the strict2662 image."""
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
BINDING_SHA = "29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a"
GROUPS = {"half_logical264": 264, "half_transactions12": 12}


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
    fixed = base.module(base.read(binding_path, BINDING_SHA), binding_path, "half_logical_input_custody")
    inputs, stages, groups = fixed.Inputs(), [], {}
    report = dict(schema="heptatorch.exact2662.original-half-logical.actual-suite.v1", status="FAIL_INCOMPLETE",
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, actual_functions=2662, actual_units=51,
        accepted_parent_mode=image.MODE, native_executed=False, Torch_executed=False,
        original_reports_modified=False, previous_PASS_transferred=False,
        original_264_and_12_cases_numeric_owner_or_error_predicates_modified=False,
        historical_refusal12_rewritten=False, all35_qualified=False,
        default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        free = shutil.disk_usage(out).free
        base.need(free >= 512 << 20, "at least512MiB free before bounded original Half gates")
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

        source_proof = entry.verify_successor.verify()
        for path in sorted(HERE.iterdir()):
            if path.is_file():producer(path, "exact2662-half-logical-" + path.name)
        for path in sorted(entry.IMAGE_PATH.parent.iterdir()):
            if path.is_file():producer(path, "common2662-image-" + path.name)
        for relative, pin in entry.PINS.items():
            producer(original / relative, "original-" + relative.replace("/", "__"), pin)
        producer(binding_path, "original-input-custody.py", BINDING_SHA)
        producer(original / "tests/current_runtime_process.py", "original-process-supervisor.py", PROCESS_SHA)
        process = base.module(inputs.bind(original / "tests/current_runtime_process.py", PROCESS_SHA),
            original / "tests/current_runtime_process.py", "half_logical_process_supervisor")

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
            base.need(receipt["argv"] == command and not receipt.get("terminated_process_groups")
                and receipt["started"] is True and receipt["exit_code"] == 0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                and not receipt.get("timed_out") and not receipt.get("execution_error")
                and not receipt.get("error") and receipt["cleanup_errors"] == []
                and receipt["running_descendants_after_cleanup"] == [], "complete original process exit and EOF: " + label)

        flags = [sys.executable, "-I", "-S", "-B"]
        checker = HERE / "build_read.py"
        inputs.bind(checker)
        recheck = flags + [checker]
        before_path = out / "complete-build-before.json"
        run("complete-build-before", recheck + ["--output", before_path], 1800)
        before = json.loads(inputs.bind(before_path))
        contract = image.validate(before, build_report, inputs.bind)
        top = json.loads(inputs.bind(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        derivations = {}
        for name, raw in entry.planned(original).items():
            path = out / "derivations" / name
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
        admission, profile, driver, reference, native = entry.install(config_path)
        profile.admit_build(build, inputs.bind)
        unused, inverse = profile.restore_800(inputs.bind(build / "runtime.hepta", image.SOURCE), inputs.bind)
        save(out / "complete2662-original800-source-inverse.json", inverse)
        inputs.bind(out / "complete2662-original800-source-inverse.json")
        fixed_reference = reference.restore(original, out / "reference", inputs.bind)
        report["fixed_reference_report_sha256"] = reference.REPORT
        report["fixed_reference_archive_sha256"] = reference.ARCHIVE
        report["fixed_reference_members"] = 375
        build_sha = base.sha(inputs.bind(build / "build.json"))
        base.need(driver.GROUP_CASES == GROUPS, "whole original Half group census")
        for group, expected in GROUPS.items():
            row = dict(status="FAIL", group=group, cases=expected, native_executed=None)
            groups[group] = row
            try:
                run(group + "-native", flags + [HERE / "entry.py", "--admission-config", config_path,
                    "--build-directory", build, "--expected-build-sha256", build_sha,
                    "--output", out / group, "--group", group,
                    "--reference-directory", fixed_reference["root"]], 10800)
                actual_raw = inputs.bind(out / group / "report.json")
                actual = json.loads(actual_raw)
                population = driver.qualify(actual, original, build, build_sha, out / group, inputs)
                base.need(population["cases"] == expected
                    and population["native_sessions"] == (272 if group == "half_logical264" else 12)
                    and population["mapping_snapshots"] == (12 if group == "half_transactions12" else 0)
                    and population["additional_packet_controls"] == (52 if group == "half_logical264" else 0)
                    and population["additional_allocation_recoveries"] == (6 if group == "half_logical264" else 0),
                    "complete original cases, actual children, packet controls and transaction mappings")
                run(group + "-pure", flags + [HERE / "read.py", "--admission-config", config_path,
                    "--records", out / group, "--output", out / (group + "-pure")], 10800)
                replay_raw = inputs.bind(out / (group + "-pure") / "report.json")
                replay = json.loads(replay_raw)
                base.need(replay["status"] == "PASS_COMPLETE_ORIGINAL_HALF_LOGICAL_RAW_NUMERICAL_OWNER_REPLAY_ON_EXACT2662"
                    and replay["original_qualifier_result"] == population and replay["native_executed"] is False
                    and replay["Torch_executed"] is False and replay["all_original_files_and_modes_unchanged"] is True,
                    "complete original raw-frame numerical and captured-Owner replay")
                row.update(status="PASS", native_executed=actual["native_executed"],
                    original_qualifier_result=population, original_report=base.identity(actual_raw),
                    pure_report=base.identity(replay_raw), pure_scope=replay["pure_scope"],
                    pure_complete_files_read=replay["complete_files_read"],
                    pure_complete_file_bytes=replay["complete_file_bytes"],
                    pure_complete_Owner_archives=replay["complete_captured_Owner_archives"],
                    pure_complete_Owner_logical_bytes=replay["complete_captured_Owner_logical_bytes"])
            except BaseException as error:
                row.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
            finally:
                path = out / group / "report.json"
                if path.is_file():
                    actual_raw = inputs.bind(path)
                    actual = json.loads(actual_raw)
                    row["original_report"] = base.identity(actual_raw)
                    row["original_status"] = actual["status"]
                    row["native_executed"] = actual["native_executed"]
                    row["original_failures"] = actual["failures"]
        after_path = out / "complete-build-after.json"
        run("complete-build-after", recheck + ["--output", after_path], 1800)
        after = json.loads(inputs.bind(after_path))
        image.validate(after, build_report, inputs.bind)
        base.need(before == after, "entire paired cold-build proof before and after unchanged")
        report.update(whole_build_proofs_before_and_after_equal=True, complete_build_contract=contract,
            complete_original_gate_source_inverse=source_proof,
            complete_build_before=base.identity(inputs.bind(before_path)),
            complete_build_after=base.identity(inputs.bind(after_path)), actual_output_directory=str(out),
            original_repository=str(original), build_directory=str(build))
        base.need(inputs.recheck() == [], "all original bound input bytes and modes unchanged")
        base.need(set(groups) == set(GROUPS) and all(row["status"] == "PASS" for row in groups.values()),
                  "both complete original groups pass on this exact image")
        report.update(status="PASS_FULL_ORIGINAL_HALF_LOGICAL264_AND_TRANSACTIONS12_WITH_COMPLETE_RAW_REPLAY_ON_EXACT2662",
            cases=276, native_sessions=sum(row["original_qualifier_result"]["native_sessions"] for row in groups.values()),
            native_frames=sum(row["original_qualifier_result"]["frames"] for row in groups.values()),
            original_assertions=sum(row["original_qualifier_result"]["assertions"] for row in groups.values()))
        code = 0
    except BaseException as error:
        report.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
    finally:
        report["native_executed"] = any(row.get("native_executed") is True for row in groups.values())
        try:
            base.need(inputs.recheck() == [], "all original bound input bytes and modes unchanged")
            report["all_inputs_unchanged"] = True
        except BaseException as error:
            report.update(status="FAIL", all_inputs_unchanged=False, input_error=repr(error))
            code = 1
        report["groups"] = groups
        report["stages"] = stages
        report["inputs"] = inputs.records
        (out / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report.get(key) for key in ("status", "native_executed", "cases", "native_frames",
        "original_assertions", "error")}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
