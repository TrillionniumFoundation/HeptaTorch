#!/usr/bin/env python3
"""Run unchanged captured96 and momentum-view12 gates on the exact options2317 image."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820"
NATIVE_SHA = "b0368b0a2f0753edacfb72efe5e6a6776f8bfcce9c8a68f2bc72b2c71d0e4dd8"
FROZEN_BLOBS = {
    "tests/typed_owned_sgd_captured_v1/reference.py": "984ae9f9e734c55023d9e0ddd6d96ab78d99d616",
    "tests/typed_owned_sgd_captured_v1/run.py": "5d2fb8b87aea71d7c5d182da259692b883b1fc6c",
    "tests/typed_owned_sgd_captured_v1/owner_replay.py": "06edd85ac1c97717ab66bc9842cfbff2ef6bc1da",
    "tests/typed_owned_momentum_view_v1/run.py": "08ab86237fadf6f5c6af1e49142482d56f2ed850",
    "tests/unified_owned_sgd_v1/gate_support.py": "973ecaa1c51af70b11831d0604b8d3b85e799d8a",
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(path):
    path = Path(path).absolute()
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def content_identity(value):
    return {key: value[key] for key in ("bytes", "sha256")}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def native_child(script, arguments, logs, label):
    """Keep full child streams and only terminate the process group we create."""
    logs.mkdir(parents=True, exist_ok=True)
    stdout_path, stderr_path = logs / (label + ".stdout"), logs / (label + ".stderr")
    receipt_path = logs / (label + ".json")
    argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
    receipt = dict(argv=argv, producer=identity(script), started=False,
                   exit_code=None, timed_out=False, timeout_seconds=1800,
                   descendant_new_session_cleanup_claimed=False)
    started = time.monotonic()
    process = None
    try:
        with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
            process = subprocess.Popen(argv, stdout=stdout, stderr=stderr, start_new_session=True)
            receipt.update(started=True, pid=process.pid)
            try:
                receipt["exit_code"] = process.wait(timeout=1800)
            except subprocess.TimeoutExpired:
                receipt["timed_out"] = True
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                receipt["exit_code"] = process.wait(timeout=30)
                raise
        need(receipt["exit_code"] == 0, "original child failed: " + str(stderr_path))
        need(identity(script) == receipt["producer"], "original child source unchanged")
    except BaseException as error:
        receipt.update(error_type=type(error).__name__, error=str(error))
        if process is not None and process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait(timeout=30)
        raise
    finally:
        receipt.update(elapsed_seconds=time.monotonic() - started)
        for key, path in (("stdout", stdout_path), ("stderr", stderr_path)):
            if path.is_file():
                receipt[key] = identity(path)
        save(receipt_path, receipt)
    return identity(receipt_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--torch-python", type=Path, required=True)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    binary, output = args.binary.absolute(), args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.options2317.ancestor-regression.v1",
                  status="RUNNING", full_pytorch_rewrite_complete=False,
                  original_predicates_modified=False, source_only_results_transferred=False)
    started = time.monotonic()
    try:
        source, build = binary.parent / "runtime.hepta", binary.parent / "build.json"
        pins = {str(p): identity(p) for p in (binary, source, build, Path(__file__).resolve())}
        need(pins[str(binary)]["sha256"] == NATIVE_SHA and pins[str(source)]["sha256"] == SOURCE_SHA,
             "exact options2317 source and native image")
        need(len(re.findall(rb"^fn ", source.read_bytes(), re.M)) == 2317, "complete options2317 functions")
        declared = json.loads(build.read_text())
        need(declared["source_sha256"] == SOURCE_SHA and declared["native_sha256"] == NATIVE_SHA,
             "same native build/source binding")
        for relative, wanted in FROZEN_BLOBS.items():
            path = ROOT / relative
            raw = path.read_bytes()
            actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            need(actual == wanted, "complete unchanged original Git blob: " + relative)
            pins[str(path)] = identity(path)
        report.update(binary=pins[str(binary)], source=pins[str(source)],
                      build=pins[str(build)], producer_files=pins, frozen_git_blobs=FROZEN_BLOBS)
        support = module(ROOT / "tests/unified_owned_sgd_v1/gate_support.py", "options_ancestor_supervision")
        reference = output / "captured-reference96"
        support.supervise(args.torch_python, ROOT / "tests/typed_owned_sgd_captured_v1/reference.py",
                          ["--wheel", str(args.wheel.absolute())], reference)
        logs = output / "processes"
        native = output / "captured-native96"
        receipts = {}
        receipts["captured96"] = native_child(
            ROOT / "tests/typed_owned_sgd_captured_v1/run.py",
            ["--binary", binary, "--reference", reference, "--output", native], logs, "captured96")
        replay = output / "captured-owner-replay96.json"
        receipts["captured_replay"] = native_child(
            ROOT / "tests/typed_owned_sgd_captured_v1/owner_replay.py",
            ["--records", native, "--output", replay,
             "--negative-control", output / "captured-corruption-control"], logs, "captured-replay")
        views = output / "view-lifetimes12"
        receipts["view12"] = native_child(
            ROOT / "tests/typed_owned_momentum_view_v1/run.py",
            ["--binary", binary, "--output", views], logs, "view12")
        n = json.loads((native / "report.json").read_text())
        r = json.loads(replay.read_text())
        v = json.loads((views / "report.json").read_text())
        need(n["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_CAPTURED_SGD"
             and n["complete96"] and n["cases_executed"] == len(n["cases"]) == 96
             and len(set(n["selected_case_ids"])) == 96 and not n["unexecuted_case_ids"]
             and n["all_selected_cases_executed"] and n["all_inputs_unchanged"]
             and n["all_selected_cases_reclaimed"] and n["actual_reference_compared"]
             and n["reference_mismatches"] == 0, "all original captured96 predicates passed")
        need(n["binary"] == pins[str(binary)] and v["binary"] == pins[str(binary)],
             "both original populations ran the exact same options2317 image")
        need(n["actual_reference"]["report"] == identity(reference / "report.json")
             and n["actual_reference"]["observations"] == identity(reference / "observations.jsonl.gz"),
             "native captured96 consumes this fresh actual reference")
        need(r["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK" and r["cases"] == 96
             and r["all_selected_case_snapshots_read"] and r["exact_manifest_and_block_census"]
             and r["native_report"] == content_identity(identity(native / "report.json"))
             and r["negative_control"]["corruption_refused"] and r["negative_control"]["original_untouched"],
             "all original captured96 Owners and private corruption refusal")
        need(v["status"] == "PASS_NATIVE_TYPED_OWNED_MOMENTUM_VIEW_LIFETIME"
             and v["cases_executed"] == len(v["cases"]) == 12 and v["all_inputs_unchanged"]
             and {(row["dtype"], row["rank"], row["count"]) for row in v["cases"]}
             == {(dtype, rank, count) for dtype in (5, 6) for rank in (5, 64) for count in (0, 1, 33)}
             and all(row["all_eight_tables_reclaimed"] for row in v["cases"])
             and v["all_raw_owner_observations_read_back"] == v["owner_storage"]["actual_observations"],
             "all original twelve momentum view lifetimes and complete Owner replay")
        need(all(identity(path) == pin for path, pin in pins.items()), "all original inputs and image unchanged")
        report.update(status="PASS_OPTIONS2317_CAPTURED96_AND_VIEW12",
                      complete_captured96=True, complete_view12=True, all_inputs_unchanged=True,
                      actual_torch_executed=True, actual_native_executed=True,
                      captured96=identity(native / "report.json"), captured_replay=identity(replay),
                      captured_reference=identity(reference / "report.json"),
                      captured_reference_process=identity(reference / "capture-process.json"),
                      view12=identity(views / "report.json"), child_processes=receipts,
                      captured_frames=n["frames"], captured_caught_exceptions=n["caught_exceptions"],
                      captured_owner_observations=r["owner_observations"],
                      captured_owner_logical_bytes=r["cumulative_raw_bytes"],
                      view_frames=v["frames"], view_owner_observations=v["all_raw_owner_observations_read_back"],
                      original_declared_populations=[96, 12],
                      numerical_metadata_state_and_reclamation_predicates_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_OPTIONS2317_ANCESTOR_REGRESSION", error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in
                     ("status", "complete_captured96", "complete_view12", "captured_frames", "view_frames")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
