#!/usr/bin/env python3
"""Fresh original76 execution and complete captured-record review on integrated2322.

No new Torch run is claimed: the complete original fixed actual references and
probes are restored and bound. The existing1177 protocol adapter changes actual
grad_fn getter requests only. Native predicates and original expectations stay
unchanged; old unadapted FAIL records are not replaced or reclassified.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission
import ci_admission

FIXTURES = "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"
PROCESS = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
HISTORICAL_PROFILE = "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"
ADAPTER = "de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432"
EXPECTED = [("view26", 26), ("scalar32", 32), ("view14", 14), ("input4", 4)]


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write("\n")


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, pin=None):
        path = Path(path).resolve(strict=True)
        raw = admission.read(path, pin)
        row = admission.identity(raw)
        admission.need(self.rows.setdefault(str(path), row) == row, "unchanged complete suite input")
        return raw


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
    output.mkdir(parents=True, exist_ok=False)
    for name in ("processes", "derivations", "producers"):
        (output / name).mkdir()
    inputs = Inputs()
    stages = []
    result = dict(schema="heptatorch.integrated2322.original76.explicit-getter-suite.v1",
        status="RUNNING", native_image_functions=2322,
        actual_torch_executed_this_run=False, previous_native_PASS_transferred=False,
        original_labels_or_expected_values_modified=False,
        unadapted_legacy_failure_reclassified=False, unadapted_legacy_rerun_here=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False,
        full_pytorch_rewrite_complete=False)
    try:
        scripts = Path(__file__).resolve().parent
        producers = {}
        for name in ("admission.py", "f32.py", "f32_replay.py", "legacy76.py",
                     "legacy76_explicit.py", "legacy76_read.py", "legacy76_suite.py",
                     "ci_admission.py", "ci_entry.py"):
            path = scripts / name
            raw = inputs.bind(path)
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / name).write_bytes(raw)
        fixtures_path = original / "tests/current_runtime_fixtures.py"
        inputs.bind(fixtures_path, FIXTURES)
        inputs.bind(original / "tests/current_runtime_historical/profile.py", HISTORICAL_PROFILE)
        adapter_path = original / "tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py"
        producers[str(adapter_path)] = admission.identity(inputs.bind(adapter_path, ADAPTER))
        fixtures = admission.load(fixtures_path, "original76_complete_fixed_reference_restorer")
        reference = fixtures.restore_original76(original, output / "reference", inputs)
        baseline = fixtures.restore_baseline(original, output / "owner-baseline", inputs)
        owner_reader = fixtures.prepare_f32_reader(original, output / "owner-reader", baseline, inputs)
        process_path = original / "tests/current_runtime_process.py"
        inputs.bind(process_path, PROCESS)
        process = admission.load(process_path, "original76_complete_process_custody")

        def run(name, command, timeout):
            folder = output / "processes" / name
            folder.mkdir()
            receipt = process.execute([str(x) for x in command], folder, timeout, cwd=original)
            dump(folder / "process.json", receipt)
            stages.append(dict(name=name, receipt=receipt))
            admission.need(receipt["started"] is True and receipt["exit_code"] == 0
                           and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                           and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                           and receipt["cleanup_errors"] == []
                           and receipt["running_descendants_after_cleanup"] == [],
                           "complete original process: " + name)

        flags = [sys.executable, "-I", "-S", "-B"]
        recheck_path = output / "complete-build-recheck.json"
        run("fresh-complete-build-recheck", flags + [
            repository / "tools/current_runtime/triangle_integrated_v1/recheck.py",
            "--build-report", build_report, "--native-sha256", admission.IMAGE,
            "--output", recheck_path], 300)
        recheck = json.loads(inputs.bind(recheck_path))
        admission.need(recheck["status"] == "PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK"
                       and recheck["source_sha256"] == admission.SOURCE
                       and recheck["native_sha256"] == admission.IMAGE,
                       "exact freshly rechecked integrated2322 build")
        default_contract = ci_admission.validate_default(recheck, build_report, inputs.bind)
        top = json.loads(inputs.bind(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        config = dict(schema="heptatorch.integrated2322.original35-admission-config.v1",
            original_repository=str(original), build_directory=str(build),
            derivations_directory=str(output / "derivations"), producers=producers,
            original_profiles=dict(historical=HISTORICAL_PROFILE),
            ci_admission=ci_admission.KIND,
            paired_build_report=dict(path=str(build_report), **admission.identity(inputs.bind(build_report))),
            complete_build_recheck=dict(path=str(recheck_path),
                                        **admission.identity(inputs.bind(recheck_path))))
        config_path = output / "config.json"
        dump(config_path, config)
        build_sha = admission.sha(inputs.bind(build / "build.json"))
        run("original-native", flags + [scripts / "ci_entry.py", "--driver", "native",
            "--admission-config", config_path, "--build-directory", build,
            "--expected-build-sha256", build_sha, "--references", reference,
            "--output", output / "native"], 1800)
        native_raw = inputs.bind(output / "native/report.json")
        native = json.loads(native_raw)
        admission.need(native["status"] == "PASS" and native["cases"] == native["passed_cases"] == 76
                       and native["failed_cases"] == 0
                       and [(x["name"], x["expected_cases"]) for x in native["native_suites"]] == EXPECTED,
                       "complete original76 actual numerical qualification on the same image")
        run("complete-captured-owner-readback", flags + [scripts / "ci_entry.py", "--driver", "readback",
            "--admission-config", config_path, "--native-directory", output / "native",
            "--execution-directory", output / "processes/original-native",
            "--f32-admission-config", config_path, "--f32-reader-directory", owner_reader,
            "--expected-report-sha256", admission.sha(native_raw), "--getter-mode", "explicit",
            "--output", output / "readback"], 1800)
        readback_raw = inputs.bind(output / "readback/report.json")
        readback = json.loads(readback_raw)
        admission.need(readback["status"] == "PASS_ORIGINAL76_EXPLICIT_GETTER_AND_ALL_CAPTURED_OWNER_RECORDS"
                       and readback["counts"]["cases"] == 76
                       and readback["counts"]["frames"] == native["frames"]
                       and readback["all_captured_Owner_payloads_fully_read_and_structurally_checked"] is True,
                       "complete fresh captured-record review")
        for path, pin in list(inputs.rows.items()):
            admission.need(admission.identity(inputs.bind(Path(path), pin["sha256"])) == pin,
                           "all full fixture and producer inputs unchanged")
        result.update(status="PASS_ORIGINAL76_EXPLICIT_GETTER_ON_INTEGRATED2322",
            source_sha256=admission.SOURCE, native_sha256=admission.IMAGE,
            actual_cases=76, native_assertions=native["assertions"], native_frames=native["frames"],
            default_parent_admission=default_contract,
            complete_build_recheck=dict(path=str(recheck_path), **admission.identity(inputs.bind(recheck_path))),
            native_report=admission.identity(native_raw), readback_report=admission.identity(readback_raw),
            captured_owner_counts=readback["counts"],
            per_frame_two_endpoint_capture_claimed=False,
            missing_intermediate_Owner_states_reconstructed=False,
            original_comparison_assertions_reexecuted_by_native=True,
            original_final_qualifier_reexecuted_by_reader=True, inputs_unchanged=True)
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                                               traceback=traceback.format_exc()))
    result["processes"] = stages
    result["inputs"] = inputs.rows
    dump(output / "report.json", result)
    print(json.dumps({key: value for key, value in result.items()
                      if key in ("status", "actual_cases", "native_frames", "captured_owner_counts", "error")}))
    return 0 if result["status"] == "PASS_ORIGINAL76_EXPLICIT_GETTER_ON_INTEGRATED2322" else 1


if __name__ == "__main__":
    raise SystemExit(main())
