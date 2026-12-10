#!/usr/bin/env python3
"""Run complete original matrices and pure physical readers on one actual1036 pair."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXECUTION = HERE.parent / "activation_matrix_execution"
SOURCE = "97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105"
IMAGE = "f466f87ecf57820ea63a4573bfe0eb1a97b70e69454d79cdff88ac8501cc0e56"
PINS = {
    "tools/current_runtime/activation_matrix_execution/run_local.py":
        "bb4676f10376cd086a3e7342d520bbb8813da68ec9aa35f598a48066078cd394",
    "tools/current_runtime/activation_matrix_execution/read_main_local.py":
        "e2426da4ffff5659f4d0a15ad41e19135416818a52250d220731ec4c5b4ffb8a",
    "tools/current_runtime/integrated_activation_f32/read_composition.py":
        "137044abd1b12c64af5b35f1e82827d12b94edbe427de857c40beded4b10c74d",
}
COMPONENTS = ("softplus", "silu", "logsigmoid", "composition", "lifecycle", "backward-resource")


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def stage(output, label, arguments, timeout, processes):
    command = [str(value) for value in arguments]
    stdout, stderr = [output / "logs" / (label + suffix) for suffix in (".stdout", ".stderr")]
    intent = dict(label=label, argv=command, cwd=str(ROOT), timeout_seconds=timeout, started=False)
    save(output / "logs" / (label + ".intent.json"), intent)
    result = dict(intent, timed_out=False, forced_cleanup=False)
    started = time.monotonic()
    print(json.dumps(dict(stage=label, status="RUNNING")), flush=True)
    try:
        with stdout.open("xb") as out, stderr.open("xb") as err:
            child = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                     stdout=out, stderr=err, start_new_session=True)
            result.update(started=True, pid=child.pid)
            try:
                child.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                result.update(timed_out=True, forced_cleanup=True)
                os.killpg(child.pid, signal.SIGTERM)
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait()
            result.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
    finally:
        result["seconds"] = time.monotonic() - started
        for name, path in (("stdout", stdout), ("stderr", stderr)):
            if path.is_file():
                result[name + "_bytes"] = path.stat().st_size
                result[name + "_sha256"] = sha(path)
        processes.append(result)
        save(output / "logs" / (label + ".process.json"), result)
    need(result.get("exit_code") == 0 and not result["timed_out"],
         "actual stage failed; full original streams retained: " + label)
    print(json.dumps(dict(stage=label, status="EXITED", exit_code=0,
                          seconds=result["seconds"])), flush=True)


def physical_reader(component, derivation):
    if component == "composition":
        return ROOT / "tools/current_runtime/integrated_activation_f32/read_composition.py"
    if component in ("lifecycle", "backward-resource"):
        name = "read_" + component.replace("-", "_") + ".py"
        row = next(item for item in derivation["files"] if item["name"] == name)
        path = HERE / name
        need(row["derived_sha256"] == sha(path) and row["complete_original_byte_inverse"] is True,
             "whole original physical resource reader inverse")
        return path
    return EXECUTION / "read_main_local.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build-pair", "oracle-python", "oracle-lock", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--components", nargs="+", choices=COMPONENTS, default=list(COMPONENTS))
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated enabled suite driver")
    need(len(args.components) == len(set(args.components)), "one actual run per selected suite")
    args.build_pair = args.build_pair.resolve(strict=True)
    args.output = args.output.resolve()
    need(not args.output.exists() and not args.output.is_relative_to(ROOT), "fresh external evidence directory")
    args.output.mkdir(parents=True)
    (args.output / "logs").mkdir()
    watched = {ROOT / name: (ROOT / name).read_bytes() for name in PINS}
    for name, digest in PINS.items():
        need(sha(ROOT / name) == digest, "complete unchanged original execution or physical-reader source")
    for path in (Path(__file__).resolve(), HERE / "make_specs.py", HERE / "project.py",
                 HERE / "source-contract.json", args.build_pair / "report.json"):
        watched[path] = path.read_bytes()
    cold = json.loads(watched[args.build_pair / "report.json"])
    need(cold["status"] == "PASS_TWO_COLD_BUILDS_ONLY" and cold["source_sha256"] == SOURCE
         and cold["native_sha256"] == IMAGE and cold["functions"] == 1036,
         "the actual two-cold pair has the exact common source and image")
    derivation = {}
    if any(component in ("lifecycle", "backward-resource") for component in args.components):
        path = HERE / "resource-derivation.json"
        watched[path] = path.read_bytes()
        derivation = json.loads(watched[path])
    core = [sys.executable, "-I", "-S", "-B"]
    processes, completed, failures = [], [], []
    matrices = args.output / "matrices"
    try:
        stage(args.output, "freeze-execution-specs", [*core, HERE / "make_specs.py",
            "--build-pair", args.build_pair, "--oracle-python", args.oracle_python.absolute(),
            "--oracle-lock", args.oracle_lock.resolve(), "--output", matrices,
            "--components", *args.components], 300, processes)
        for component in args.components:
            try:
                spec_path = matrices / "specs" / (component + ".json")
                spec = json.loads(spec_path.read_bytes())
                watched[spec_path] = spec_path.read_bytes()
                live = matrices / component
                outer = args.output / (component + "-outer")
                readback = args.output / (component + "-readback")
                reader = physical_reader(component, derivation)
                watched[reader] = reader.read_bytes()
                stage(args.output, component + "-strict", [*core, EXECUTION / "run_local.py",
                    "--spec", spec_path, "--expected-spec-sha256", sha(spec_path),
                    "--output", live, "--process-output", outer, "--expected-wrapper-sha256",
                    PINS["tools/current_runtime/activation_matrix_execution/run_local.py"]],
                    spec["timeout_seconds"] + 900, processes)
                terminal = json.loads((outer / "process.json").read_bytes())
                stage(args.output, component + "-physical-replay", [*core, reader,
                    "--directory", live, "--spec", spec_path, "--expected-seal-sha256", sha(live / "seal.json"),
                    "--expected-reader-sha256", sha(reader), "--outer-terminal-status", outer / "process.json",
                    "--expected-outer-run-id", terminal["run_id"],
                    "--expected-outer-terminal-sha256", sha(outer / "process.json"),
                    "--outer-stdout", outer / "stdout.log", "--outer-stderr", outer / "stderr.log",
                    "--expected-outer-stdout-sha256", sha(outer / "stdout.log"),
                    "--expected-outer-stderr-sha256", sha(outer / "stderr.log"),
                    "--output", readback], 7200, processes)
                produced = json.loads((live / "qualification/report.json").read_bytes())
                replay = json.loads((readback / "report.json").read_bytes())
                need(all(produced.get(key) == value for key, value in spec["expected_report_fields"].items()),
                     "the complete original producer denominator and every additional control passed")
                expected_replay = ("PASS_ORIGINAL_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY" if spec["kind"] == "main"
                                   else "PASS_SAVED_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY")
                need(replay["status"] == expected_replay and replay["source_sha256"] == SOURCE
                     and replay["native_sha256"] == IMAGE and replay["functions"] == 1036
                     and replay["all_original_requests_responses_and_owner_bytes_consumed"] is True
                     and replay["complete_prespawn_source_and_terminal_evidence_census_verified"] is True
                     and replay["native_executed_by_reader"] is False and replay["Torch_executed_by_reader"] is False,
                     "pure independent replay consumed the entire original numerical and physical evidence")
                completed.append(dict(component=component, producer_status=produced["status"],
                    reader_status=replay["status"], expected_report_fields=spec["expected_report_fields"],
                    spec_sha256=sha(spec_path), seal_sha256=sha(live / "seal.json"),
                    producer_report_sha256=sha(live / "qualification/report.json"),
                    reader_report_sha256=sha(readback / "report.json")))
                print(json.dumps(dict(component=component, status="PASS_STRICT_AND_PHYSICAL_REPLAY")), flush=True)
            except BaseException:
                failure = dict(component=component, traceback=traceback.format_exc(), status="FAIL")
                save(args.output / (component + "-failure.json"), failure)
                failures.append(failure)
                print(json.dumps(dict(component=component, status="FAIL_ORIGINAL_EVIDENCE_RETAINED")), flush=True)
        need(all(path.read_bytes() == raw for path, raw in watched.items()), "all suite inputs unchanged")
        report = dict(schema="heptatorch.integrated-logsigmoid-f32.selected-matrices.v1",
            status="PASS_ALL_SELECTED_STRICT_AND_PHYSICAL_REPLAY" if not failures else "FAIL_SELECTED_MATRICES",
            source_sha256=SOURCE, native_sha256=IMAGE, functions=1036, selected=args.components,
            completed=completed, failures=failures, processes=processes,
            every_selected_suite_completed=len(completed) == len(args.components),
            full_six_suite_qualification=len(completed) == 6 and set(args.components) == set(COMPONENTS),
            full_pytorch_rewrite_complete=False)
        save(args.output / "report.json", report)
        need(not failures, "one or more original complete gates failed; all actual evidence retained")
    except BaseException:
        save(args.output / "failure.json", dict(status="FAIL", traceback=traceback.format_exc(),
             completed=completed, failures=failures, processes=processes,
             full_pytorch_rewrite_complete=False))
        raise


if __name__ == "__main__":
    main()
