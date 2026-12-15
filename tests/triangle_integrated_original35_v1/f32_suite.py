#!/usr/bin/env python3
"""Restore fixed original F32 observations, run integrated2322, then replay all Owners."""
import argparse
import json
from pathlib import Path
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission
import f32

HISTORICAL_PROFILE = "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"
FIXTURES = "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "original-repository", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                   "explicit isolated Python with original assertions enabled")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    (output / "derivations").mkdir()
    (output / "producers").mkdir()
    result = dict(status="RUNNING", full_pytorch_rewrite_complete=False, all35_groups_qualified=False,
                  default_runtime_promotion_qualified=False, actual_torch_executed_this_run=False,
                  previous_native_PASS_transferred=False, original_expected_values_modified=False)
    processes = []
    try:
        scripts = Path(__file__).resolve().parent
        producers = {}
        for name in ("admission.py", "f32.py", "f32_replay.py", "f32_suite.py"):
            path = scripts / name
            raw = admission.read(path)
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / name).write_bytes(raw)
        admission.read(original / "tests/sum_f32_review/fusion.py", f32.FUSION)
        admission.read(original / "tests/sum_f32_review/fusion_support.py", f32.SUPPORT)
        admission.read(original / "tests/current_runtime_historical/profile.py", HISTORICAL_PROFILE)
        admission.read(original / "tests/current_runtime_fixtures.py", FIXTURES)
        fixtures = admission.load(original / "tests/current_runtime_fixtures.py", "f32_original_fixed_fixture_restorer")
        baseline = fixtures.restore_baseline(original, output / "baseline")
        reference = fixtures.restore_f32_reference(original, output / "reference")
        reader = fixtures.prepare_f32_reader(original, output / "reader", baseline)
        process_module = admission.load(original / "tests/current_runtime_process.py", "f32_original_complete_process")

        def run(name, command, timeout):
            folder = output / "processes" / name
            folder.mkdir()
            receipt = process_module.execute([str(x) for x in command], folder, timeout, cwd=original)
            dump(folder / "process.json", receipt)
            processes.append(dict(name=name, receipt=receipt))
            admission.need(receipt["started"] is True and receipt["exit_code"] == 0
                           and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                           and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                           and receipt["cleanup_errors"] == [], "complete original process: " + name)

        recheck_path = output / "complete-build-recheck.json"
        run("fresh-complete-build-recheck", [sys.executable, "-I", "-S", "-B",
            repository / "tools/current_runtime/triangle_integrated_v1/recheck.py", "--build-report", build_report,
            "--native-sha256", admission.IMAGE, "--output", recheck_path], 300)
        recheck = json.loads(admission.read(recheck_path))
        admission.need(recheck["status"] == "PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK",
                       "fresh full paired build reader succeeded")
        top = json.loads(admission.read(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        config = dict(schema="heptatorch.integrated2322.original35-admission-config.v1",
                      original_repository=str(original), build_directory=str(build),
                      derivations_directory=str(output / "derivations"), producers=producers,
                      original_profiles=dict(historical=HISTORICAL_PROFILE),
                      complete_build_recheck=dict(path=str(recheck_path), **admission.identity(admission.read(recheck_path))))
        dump(output / "config.json", config)
        build_sha = admission.sha(admission.read(build / "build.json"))
        common = [sys.executable, "-I", "-S", "-B"]
        native_command = common + [scripts / "f32.py", "--admission-config", output / "config.json",
            "--repository", original, "--binary", build / "heptatorch", "--source", build / "runtime.hepta",
            "--build-report", build / "build.json", "--reference", reference / "actual/report.json",
            "--reader-directory", reader, "--output", output / "native",
            "--expected-source-sha256", admission.SOURCE, "--expected-native-sha256", admission.IMAGE,
            "--expected-build-sha256", build_sha, "--expected-reference-sha256",
            "c86b0a9384c788eaf7765480b022416075a0e3aa38455f48dcbd7f40476cecb0"]
        run("original-native", native_command, 1800)
        run("complete-original-qualification-and-owner-replay", common + [scripts / "f32_replay.py",
            "--admission-config", output / "config.json", "--native-directory", output / "native",
            "--reader-directory", reader, "--output", output / "replay"], 1800)
        native = json.loads(admission.read(output / "native/report.json"))
        replay = json.loads(admission.read(output / "replay/report.json"))
        admission.need(native["status"] == "PASS" and replay["status"] ==
                       "PASS_COMPLETE_ORIGINAL_F32_17_2322_QUALIFICATION_AND_OWNER_REPLAY", "both new executions pass")
        for path, pin in producers.items():
            admission.need(admission.identity(admission.read(path, pin["sha256"])) == pin, "all qualification producers unchanged")
        result.update(status="PASS_ORIGINAL_F32_17_ONLY_ON_INTEGRATED2322",
                      source_sha256=admission.SOURCE, native_sha256=admission.IMAGE,
                      qualification=replay["qualification"], complete_owner_counts=replay["complete_owner_replay"]["counts"],
                      complete_native_files=replay["complete_native_files"], original_dtype_failures_retained=True,
                      native_report=admission.identity(admission.read(output / "native/report.json")),
                      replay_report=admission.identity(admission.read(output / "replay/report.json")), producers=producers)
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    result["processes"] = processes
    dump(output / "report.json", result)
    print(json.dumps({k:v for k,v in result.items() if k in ("status", "qualification", "complete_owner_counts", "error")}))
    return 0 if result["status"] == "PASS_ORIGINAL_F32_17_ONLY_ON_INTEGRATED2322" else 1


if __name__ == "__main__":
    raise SystemExit(main())
