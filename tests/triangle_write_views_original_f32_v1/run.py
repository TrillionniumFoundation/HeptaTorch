#!/usr/bin/env python3
"""Execute the original F32 17 gate and all complete Owner records on exact2350."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry

image, base = entry.image, entry.image.base
FIXTURES = "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"
PROCESS = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
HISTORICAL = "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"
ORIGINAL_SUM_INPUTS = "7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca"
REFERENCE = "c86b0a9384c788eaf7765480b022416075a0e3aa38455f48dcbd7f40476cecb0"


def dump(path, value):
    with Path(path).open("xb") as stream:
        stream.write(image.json_bytes(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "original-repository", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "isolated unoptimized Python with original assertions enabled")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    output = args.output.resolve()
    base.need(not output.is_relative_to(original) and not output.is_relative_to(build_report.parent)
              and not output.is_relative_to(HERE), "independent new evidence outside all frozen inputs")
    output.mkdir(parents=True, exist_ok=False)
    for name in ("producers", "derivations", "processes"):
        (output / name).mkdir()
    original_input_path = original / "tests/current_runtime_legacy/sum32.py"
    original_inputs = base.module(base.read(original_input_path, ORIGINAL_SUM_INPUTS), original_input_path,
                                  "original_input_custody_for2350_f32")
    inputs, stages = original_inputs.Inputs(), []
    result = dict(schema="heptatorch.write-views2350.original-f32-full-suite.v1", status="RUNNING",
        group="sum_f32_17", source_sha256=image.SOURCE, native_sha256=image.IMAGE,
        native_image_functions=2350, accepted_parent_mode=image.MODE,
        fixed_original_commit="44876618468875bd9620ac8d9dea3e4ad814e9d5",
        actual_Torch_executed_this_run=False, previous_native_PASS_transferred=False,
        original_expected_values_or_numerical_owner_error_predicates_modified=False,
        original_twelve_reader_files_modified=False, original_reports_modified=False,
        historical_parent_cold_build_reexecuted=False, default_parent_mode_qualified=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False,
        full_pytorch_rewrite_complete=False)
    try:
        producers = {}

        def producer(path, name, pin=None):
            path = Path(path).resolve(strict=True)
            raw = inputs.bind(path, pin)
            producers[str(path)] = base.identity(raw)
            copied = output / "producers" / name
            copied.write_bytes(raw)
            base.need(inputs.bind(copied) == raw, "complete fixed producer copy")

        for name in ("entry.py", "run.py"):
            producer(HERE / name, "new2350-f32-" + name)
        producer(entry.IMAGE_PATH, "exact2350-image-admission.py", entry.IMAGE_PIN)
        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)
        producer(image.COMMON / "f32.py", "frozen2322-f32.py", entry.F32)
        producer(image.COMMON / "f32_replay.py", "frozen2322-f32-replay.py", entry.REPLAY)
        producer(original_input_path, "original-input-custody.py", ORIGINAL_SUM_INPUTS)
        producer(original / "tests/current_runtime_historical/profile.py", "original-historical-profile.py", HISTORICAL)
        fixture_path = original / "tests/current_runtime_fixtures.py"
        producer(fixture_path, "original-fixtures.py", FIXTURES)
        fixtures = base.module(inputs.bind(fixture_path, FIXTURES), fixture_path,
                               "fixed_original_f32_references_for2350")
        baseline = fixtures.restore_baseline(original, output / "baseline", inputs)
        reference = fixtures.restore_f32_reference(original, output / "reference", inputs)
        reader = fixtures.prepare_f32_reader(original, output / "reader", baseline, inputs)
        process_path = original / "tests/current_runtime_process.py"
        producer(process_path, "original-process-supervisor.py", PROCESS)
        supervisor = base.module(inputs.bind(process_path, PROCESS), process_path,
                                 "original_f32_process_custody_for2350")

        def run(name, command, timeout):
            directory = output / "processes" / name
            directory.mkdir()
            command = [str(item) for item in command]
            dump(directory / "request.json", dict(command=command, cwd=str(original),
                timeout_seconds=timeout, isolated_python=True))
            receipt = supervisor.execute(command, directory, timeout, cwd=original)
            dump(directory / "process.json", receipt)
            stages.append(dict(name=name, receipt=receipt))
            base.need(json.loads(inputs.bind(directory / "runner.json")) == receipt
                and json.loads(inputs.bind(directory / "process.json")) == receipt,
                "whole original coordinator receipt join: " + name)
            inputs.bind(directory / "request.json")
            for stream in ("stdout", "stderr"):
                raw = inputs.bind(directory / ("runner." + stream), receipt[stream + "_sha256"])
                base.need(len(raw) == receipt[stream + "_bytes"], "complete original coordinator stream")
            base.need(receipt["started"] is True and receipt["exit_code"] == 0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == [],
                "whole original process exit, EOF and cleanup: " + name)

        flags = [sys.executable, "-I", "-S", "-B"]
        rechecker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"
        inputs.bind(rechecker)
        recheck = flags + [rechecker, "--build-report", build_report, "--native-sha256", image.IMAGE,
                           "--source-sha256", image.SOURCE]
        before_path = output / "complete-build-before.json"
        run("complete-build-before", recheck + ["--output", before_path], 300)
        before = json.loads(inputs.bind(before_path))
        contract = image.validate(before, build_report, inputs.bind)
        top = json.loads(inputs.bind(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        derivations = {}
        for name, body in entry.planned().items():
            path = output / "derivations" / name
            path.write_bytes(body)
            producers[str(path)] = base.identity(inputs.bind(path))
            derivations[name] = dict(path=str(path), **base.identity(body))
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
            original_repository=str(original), build_directory=str(build),
            derivations_directory=str(output / "derivations"), producers=producers,
            executed_derivations=derivations, original_profiles=dict(historical=HISTORICAL),
            paired_build_report=dict(path=str(build_report), **base.identity(inputs.bind(build_report))),
            complete_build_recheck=dict(path=str(before_path), **base.identity(inputs.bind(before_path))))
        config_path = output / "config.json"
        dump(config_path, config)
        inputs.bind(config_path)
        admission, f32 = entry.install(config_path)
        profile = admission.Profile(config_path)
        profile.admit_build(build, inputs.bind)
        unused800, proof800 = profile.restore_800(inputs.bind(build / "runtime.hepta", image.SOURCE), inputs.bind)
        dump(output / "complete2350-original800-inverse.json", proof800)
        inputs.bind(output / "complete2350-original800-inverse.json")
        build_sha = base.sha(inputs.bind(build / "build.json"))
        run("native", flags + [HERE / "entry.py", "--admission-config", config_path,
            "--repository", original, "--binary", build / "heptatorch", "--source", build / "runtime.hepta",
            "--build-report", build / "build.json", "--reference", reference / "actual/report.json",
            "--reader-directory", reader, "--output", output / "native", "--expected-source-sha256", image.SOURCE,
            "--expected-native-sha256", image.IMAGE, "--expected-build-sha256", build_sha,
            "--expected-reference-sha256", REFERENCE], 1800)
        run("pure", flags + [HERE / "entry.py", "--pure", "--admission-config", config_path,
            "--native-directory", output / "native", "--reader-directory", reader,
            "--output", output / "readback"], 1800)
        native_path, replay_path = output / "native/report.json", output / "readback/report.json"
        native_raw, replay_raw = inputs.bind(native_path), inputs.bind(replay_path)
        native, replay = json.loads(native_raw), json.loads(replay_raw)
        base.need(native["status"] == "PASS"
            and replay["status"] == "PASS_COMPLETE_ORIGINAL_F32_17_2350_QUALIFICATION_AND_OWNER_REPLAY"
            and replay["source_sha256"] == image.SOURCE and replay["native_sha256"] == image.IMAGE
            and replay["complete_owner_replay"]["counts"]["frames"] == native["frames"] == 8194
            and replay["complete_owner_replay"]["counts"]["sessions"] == 33,
            "same exact2350 original F32 gate and all original Owner sessions")
        after_path = output / "complete-build-after.json"
        run("complete-build-after", recheck + ["--output", after_path], 300)
        after = json.loads(inputs.bind(after_path))
        base.need(before == after and image.validate(after, build_report, inputs.bind) == contract,
                  "all paired build inputs, complete products and records unchanged after both gates")
        errors = inputs.recheck()
        base.need(not errors, "all complete original reference, producer and process inputs unchanged")
        result.update(status="PASS_ORIGINAL_F32_17_AND_COMPLETE_OWNER_REPLAY_ON_EXACT2350",
            original_final_qualification=replay["qualification"], complete_owner_counts=replay["complete_owner_replay"]["counts"],
            complete_native_files=replay["complete_native_files"], complete_native_bytes=replay["complete_native_bytes"],
            original_dtype_failures_retained=True, original800_full_inverse=True,
            native_report=dict(path=str(native_path), **base.identity(native_raw)),
            readback_report=dict(path=str(replay_path), **base.identity(replay_raw)),
            complete_build_before=dict(path=str(before_path), **base.identity(inputs.bind(before_path))),
            complete_build_after=dict(path=str(after_path), **base.identity(inputs.bind(after_path))),
            explicit_image_admission=contract, all_inputs_unchanged=True, input_recheck_errors=[])
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc()))
    result["processes"], result["inputs"] = stages, inputs.rows
    dump(output / "report.json", result)
    print(json.dumps({key: value for key, value in result.items() if key in
        ("status", "original_final_qualification", "complete_owner_counts", "error")}))
    return 0 if result["status"] == "PASS_ORIGINAL_F32_17_AND_COMPLETE_OWNER_REPLAY_ON_EXACT2350" else 1


if __name__ == "__main__":
    raise SystemExit(main())
