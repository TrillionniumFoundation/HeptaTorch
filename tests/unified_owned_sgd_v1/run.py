#!/usr/bin/env python3
"""Run original owned-SGD16 and long5 on a bound current image, then actual Torch comparison."""
import argparse
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_support import HERE, SELECTED, Inputs, bind_build, dump, frozen, identity, need, replay_adapter, supervise
from reference_input import read as read_reference


def run_worker(inputs, phase, group, index, binary, native_sha, reference, directory, output):
    argv = [sys.executable, "-I", "-S", "-B", str(HERE / "worker.py"), "--phase", phase,
            "--group", group, "--index", str(index), "--binary", str(binary),
            "--expected-native-sha", native_sha, "--reference", str(reference),
            "--case-directory", str(directory), "--output", str(output)]
    producer = identity(inputs.read(HERE / "worker.py"))
    start = time.monotonic()
    receipt = dict(argv=argv, producer=producer, started=False, exit_code=None,
                   stdout_EOF=False, stderr_EOF=False, timed_out=False, timeout_seconds=900)
    stdout = stderr = b""
    try:
        process = subprocess.run(argv, capture_output=True, timeout=900)
        stdout, stderr = process.stdout, process.stderr
        receipt.update(started=True, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        receipt.update(started=True, timed_out=True, error=repr(error))
        raise
    finally:
        output.mkdir(parents=True, exist_ok=True)
        (output / "capture.stdout").write_bytes(stdout)
        (output / "capture.stderr").write_bytes(stderr)
        receipt.update(elapsed_seconds=time.monotonic()-start, stdout=identity(stdout), stderr=identity(stderr))
        dump(output / "capture-process.json", receipt)
    need(receipt["exit_code"] == 0, "original " + phase + " worker failed: " + str(output / "capture.stderr"))
    result = inputs.json(output / "report.json")
    need(result["process"]["argv"] == argv and result["phase"] == phase
         and result["group"] == group and result["index"] == index
         and result["selected_new_native_sha256"] == native_sha, "whole actual worker identity")
    for name in ("capture.stdout", "capture.stderr", "capture-process.json"):
        inputs.read(output / name)
    return result, identity(inputs.read(output / "capture-process.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "reference", "torch-python", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha", required=True)
    parser.add_argument("--expected-native-sha", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use unoptimized isolated Python -I -S -B for the native coordinator")
    resource.setrlimit(resource.RLIMIT_CPU, (1800, 1800))
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    manifest, specification = frozen(inputs)
    for name in ("run.py", "worker.py", "gate_support.py", "reference_input.py", "compare.py", "stream_store.py"):
        inputs.read(HERE / name)
    binary = args.binary.resolve(strict=True)
    binding = bind_build(inputs, binary, args.expected_source_sha, args.expected_native_sha)
    reference_root = args.reference.resolve(strict=True)
    original, schedules, reference = read_reference(inputs, reference_root, manifest, specification)
    _, replay_binding = replay_adapter(inputs, args.expected_native_sha)
    report = dict(schema="heptatorch.unified-owned-sgd.native21.v1", status="RUNNING", binding=binding,
        reference=reference, frozen_sources=manifest["files"], groups=dict(original16=[], schedule5=[]),
        replay_binding=replay_binding, Version_exceptions_allowed=0,
        original_explicit_state_283_gap="OPEN_UNCHANGED", original_qualification_replayed=False,
        full_original35_acceptance=False, complete_private_reference_custody=False,
        typed_optimizer_support_claimed=False, full_pytorch_rewrite_complete=False,
        actual_native_executed=True, actual_torch_comparison=False, pure_replay_complete=False,
        pure_replay_process_separate=True, serial_native_and_pure_workers=True)
    current = None
    try:
        recipes = specification["independent_groups"]["original_schedule5"]["schedules"]
        tasks = [("original16", index, original[index-1], None) for index in SELECTED]
        tasks += [("schedule5", index, observed, recipe)
                  for index, (recipe, observed) in enumerate(zip(recipes, schedules), 1)]
        for group, index, observed, recipe in tasks:
            current = dict(group=group, index=index, case=observed["case"])
            relative = Path("native") / group / ("case-" + str(index).zfill(2))
            directory = output / relative
            native_dir = output / "workers" / ("native-" + group + "-" + str(index).zfill(2))
            native, native_receipt = run_worker(inputs, "native", group, index, binary,
                args.expected_native_sha, reference_root, directory, native_dir)
            need(native["status"] == "PASS_COMPLETE_ORIGINAL_NATIVE_CASE_ON_CURRENT_IMAGE",
                 "complete original native case in one actual worker")
            pure_dir = output / "pure" / group / directory.name
            pure, pure_receipt = run_worker(inputs, "pure", group, index, binary,
                args.expected_native_sha, reference_root, directory, pure_dir)
            need(pure["status"] == "PASS_COMPLETE_ORIGINAL_PREDICATES_ON_CURRENT_CAPTURE"
                 and pure["complete_case_report_equal"] and pure["complete_original_transport_and_event_bytes_consumed"]
                 and pure["case_report"] == native["case_report"]
                 and pure["actual_original_pid"] == native["actual_original_pid"]
                 and pure["replay_binding"] == replay_binding,
                 "all original predicates reconstructed in the independent pure worker")
            row = inputs.json(directory / "case-report.json", native["case_report"])
            need(row["frames"] == native["frames"] == pure["frames"]
                 and row["full_owner_captures"] == native["full_Owner_captures"] == pure["full_Owner_captures"],
                 "complete native/pure frame and Owner denominator")
            pure_path = pure_dir / "report.json"
            entry = dict(index=index, case=observed["case"], path=relative.as_posix(), status=row["status"],
                report=identity(inputs.read(directory / "case-report.json")),
                pure_report=identity(inputs.read(pure_path)), actual_pid=native["actual_original_pid"],
                native_worker_receipt=native_receipt, pure_worker_receipt=pure_receipt,
                frames=row["frames"], full_Owner_captures=row["full_owner_captures"],
                final_eight_table_reclamation=row["reclamation"]["complete_eight_tables_reclaimed"],
                steps=len(row.get("steps", [])), family_zero_observations=pure["family_zero_observations"])
            report["groups"][group].append(entry)
            need(identity(inputs.read(binary))["sha256"] == args.expected_native_sha, "whole executable unchanged between children")
            print(json.dumps(dict(group=group, index=index, case=observed["case"], frames=row["frames"],
                                  status="PASS_NATIVE_AND_FULL_PURE_REPLAY"), sort_keys=True), flush=True)
        original_entries, long_entries = report["groups"]["original16"], report["groups"]["schedule5"]
        need([entry["index"] for entry in original_entries] == SELECTED
             and [entry["steps"] for entry in long_entries] == [64, 64, 64, 64, 32]
             and all(entry["final_eight_table_reclamation"] for entry in original_entries + long_entries),
             "all original16 and five complete trajectories, with all eight Owner tables reclaimed")
        report.update(status="PASS_CURRENT_NATIVE21_AND_COMPLETE_PURE_REPLAY", pure_replay_complete=True,
            counts=dict(original16=16, schedule5=5, steps=288, native_children=21,
                        frames=sum(entry["frames"] for entry in original_entries + long_entries),
                        full_Owner_captures=sum(entry["full_Owner_captures"] for entry in original_entries + long_entries),
                        family_zero_observations=sum(entry["family_zero_observations"] for entry in original_entries + long_entries)))
        inputs.recheck()
        dump(output / "native-capture.json", report)
        capture_pin = identity(inputs.read(output / "native-capture.json"))
        receipt = supervise(args.torch_python, HERE / "compare.py",
            ["--wheel", args.wheel.absolute(), "--reference", reference_root, "--native-capture", output,
             "--expected-capture-sha", capture_pin["sha256"]], output / "actual-comparison")
        numeric = inputs.json(output / "actual-comparison/report.json")
        need(numeric["status"] == "PASS_ACTUAL_TORCH_OWNED_SGD_LONG5_NUMERIC"
             and numeric["native_capture"] == capture_pin and numeric["reference"] == reference
             and numeric["steps"] == 288 and numeric["failed_numeric_queries"] == 0,
             "actual fixed Torch comparison consumed exactly this complete capture")
        need(bind_build(inputs, binary, args.expected_source_sha, args.expected_native_sha) == binding,
             "complete actual source, tools, objects and process records unchanged")
        inputs.recheck()
        report.update(status="PASS_UNIFIED_OWNED_SGD16_AND_LONG5_ACTUAL_TORCH", actual_torch_comparison=True,
                      actual_torch_executed=True, numeric_comparison=identity(inputs.read(output / "actual-comparison/report.json")),
                      numeric_queries=numeric["numeric_queries"], compared_values=numeric["compared_values"],
                      max_absolute_error=numeric["max_absolute_error"], comparison_process=receipt,
                      original_numerical_metadata_owner_predicates_unchanged=True,
                      complete_input_files=len(inputs.records))
    except BaseException as error:
        report.update(status="FAIL", failed_case=current,
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "counts", "numeric_queries", "compared_values", "max_absolute_error")}, sort_keys=True))


if __name__ == "__main__":
    main()
