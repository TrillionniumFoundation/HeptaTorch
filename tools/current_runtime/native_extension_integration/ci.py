#!/usr/bin/env python3
"""Require all original 27 and both new operator matrices on two cold native builds."""
import argparse
from contextlib import nullcontext
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = HERE.parents[2]
EXTRA = ("half-log", "leaky-relu-f32")


def load(name):
    path = HERE / (name + ".py")
    spec = importlib.util.spec_from_file_location("extension_ci_" + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def save(path, value):
    temporary = path.with_name(path.name + ".pending")
    try:
        with temporary.open("x") as stream:
            stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def run(args):
    adapter, project = load("adapter"), load("project")
    watched = {str(path): sha(path) for path in HERE.iterdir() if path.is_file()}
    # The manifest includes local observer imports outside current_runtime as
    # well as the complete native projection and adapted-runner inputs.
    watched.update(project.input_inventory())
    driver = adapter.module("ci.py")
    required = tuple(driver.ORIGINAL19) + tuple(driver.SUITES) + EXTRA
    need(len(required) == len(set(required)) == 29, "all 29 distinct observer suites are required")
    report = {"schema": "heptatorch.native-extension-integration.v1", "status": "RUNNING",
              "phase": "source-adapters", "required_suites": list(required), "suites": [],
              "full_candidate_qualified": False, "original27_qualification_pending": True,
              "source_inputs": watched, "processes": [], "canonical_credit": False,
              "full_pytorch_rewrite_complete": False}
    save(args.output / "run.json", report)
    core = [sys.executable, "-I", "-S", "-B"]
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")

    def stage(name, command, oracle=False):
        argv = [str(value) for value in command]
        stdout, stderr = [args.output / "logs" / (name + suffix) for suffix in (".stdout", ".stderr")]
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        started, timed_out = time.monotonic(), False
        lock = args.oracle_lock.open("a+b") if oracle and args.oracle_lock else nullcontext()
        with lock as held:
            if held is not None:
                fcntl.flock(held.fileno(), fcntl.LOCK_EX)
            with stdout.open("xb") as out, stderr.open("xb") as err:
                child = subprocess.Popen(argv, cwd=REPOSITORY, env=environment, stdout=out, stderr=err,
                                         start_new_session=True)
                try:
                    child.wait(timeout=1800)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
        row = {"name": name, "argv": argv, "exit_code": child.returncode,
               "seconds": time.monotonic() - started, "timed_out": timed_out,
               "stdout_EOF": True, "stderr_EOF": True,
               "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)}
        save(args.output / "logs" / (name + ".process.json"), row)
        report["processes"].append(row)
        save(args.output / "run.json", report)
        need(child.returncode == 0 and not timed_out, "extension integration stage failed: " + name +
             "\n" + stderr.read_text()[-8000:])

    stage("source-adapters", [*core, HERE / "adapter.py", "--output", args.output / "source-adapters.json"])
    (args.output / "executed-adapters").mkdir()
    for name in adapter.PINS:
        raw, identity = adapter.adapt(name)
        (args.output / "executed-adapters" / name).write_bytes(raw)
        save(args.output / "executed-adapters" / (name + ".json"), identity)
    report["phase"] = "original27"
    save(args.output / "run.json", report)
    inherited = driver.run(args)
    need(inherited["status"] == "SCOPED_PASS" and inherited["full_candidate_qualified"] and
         not inherited["original19_qualification_pending"] and len(inherited["suites"]) == 27 and
         {row["suite"] for row in inherited["suites"]} == set(required[:-2]),
         "all 27 original matrices must actually pass on the new image")
    first, second = [args.output / name / "native" for name in ("first", "second")]
    builds = [json.loads((path / "build.json").read_bytes()) for path in (first, second)]
    need(all(row["functions"] == project.FUNCTIONS and len(row["units"]) == 17 and
             row["status"] == "PASS_NATIVE_BUILD_ONLY" for row in builds),
         "both complete native builds and all seventeen objects are required")
    need(builds[0]["source_sha256"] == builds[1]["source_sha256"] == inherited["source_sha256"] and
         builds[0]["native_sha256"] == builds[1]["native_sha256"] == inherited["native_sha256"] and
         builds[0]["units"] == builds[1]["units"], "cold builds or original-observer image differ")
    inherited_sha = sha(args.output / "inherited27.json")
    report.update(phase="new2", original27_qualification_pending=False,
                  inherited27_report_sha256=inherited_sha, suites=inherited["suites"],
                  functions=project.FUNCTIONS, units=17, two_cold_builds_identical=True,
                  source_sha256=inherited["source_sha256"], native_sha256=inherited["native_sha256"])
    save(args.output / "run.json", report)
    predecessor = args.output / "extension-predecessor"
    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    stage("extension-predecessor-project", [*core, RUNTIME / "half_log/project.py", "--parent-source", parent,
          "--predecessor", "--output", predecessor])
    stage("extension-predecessor-build", [*core, RUNTIME / "build.py", "--manifest", predecessor / "source/manifest.json",
          "--source-root", predecessor / "source", "--compiler", args.prepared_runtime / "inputs/stack-module-compiler",
          "--linker", args.prepared_runtime / "inputs/generator-session-linker", "--output", predecessor / "native"])
    for name in EXTRA:
        output = args.observer_output / "observers" / name
        stage("observe-" + name, [args.oracle_python, "-I", "-B", HERE / "extension_replay.py", name,
              "--repository", REPOSITORY, "--parent-source", parent, "--build", first, "--second-build", second,
              "--predecessor-build", predecessor / "native", "--install-report", args.install_report,
              "--output", output], oracle=True)
        path = output / ("result.json" if name == "half-log" else "report.json")
        result = json.loads(path.read_bytes())
        need(result["source_sha256"] == report["source_sha256"] and
             result["native_sha256"] == report["native_sha256"] and len(result["oracle_checks"]) == 11 and
             all(value is True for value in result["oracle_checks"].values()),
             "new observer must qualify this image with the complete locked oracle")
        if name == "half-log":
            need(result["status"] == "SCOPED_PASS" and result["different_cases"] == 0 and
                 result["case_count"] == 844 and result["elements"] == 968310 and not result["minimal"] and
                 result["two_cold_builds_identical"] and result["legacy_case_count"] == 72 and
                 result["legacy_accepted"] == 0 and result["legacy_refused"] == 72,
                 "the entire Half log matrix and original predecessor refusals are required")
            need(len(result["actual_input_encoding_census"]) == 6 and
                 all(row["each_encoding_once"] and row["unique_encodings"] == 65536
                     for row in result["actual_input_encoding_census"]), "all six full log encoding censuses required")
            need(tuple(len(result[key]) for key in ("mutation_controls", "resource_controls", "transports")) ==
                 (2, 2, 7), "all log mutation, allocation and transport controls remain required")
            count = result["case_count"]
        else:
            need(result["status"] == "PASS" and result["cases"] == 2220 and
                 result["view_backward_cases"] == 970 and result["direct_leaf_cases"] == 280 and
                 result["backward_cases"] == 1110 and result["geometry_count"] == 97 and
                 result["resource_controls"] == 2 and result["predecessor_refusals"] == 20 and
                 len(result["slopes"]) == 10 and result["all_inputs_unchanged"] and
                 result["native_executed"] and result["pytorch_executed"],
                 "the complete forward and reverse LeakyReLU matrix is required")
            counts = {}
            for control in result["controls"]:
                counts[control["name"]] = counts.get(control["name"], 0) + 1
            need(counts == {"preserved-round-opcode27": 4, "saved-version": 3,
                            "retained-input-and-strided-seeds": 2, "fanout-owned-contributions": 1,
                            "composed-and-mutated-output": 2, "unsupported-dtype": 5,
                            "nonfinite-slope": 4, "stale-handle": 1, "actual-allocation-refusal": 2,
                            "predecessor-refusal": 20, "predecessor-terminal": 1},
                 "all LeakyReLU protocol, preserved-round, ownership and allocation controls are required")
            count = result["cases"]
        report["suites"].append({"suite": name, "status": "SCOPED_PASS", "cases": count,
                                "source_sha256": result["source_sha256"], "native_sha256": result["native_sha256"],
                                "report_sha256": sha(path),
                                "observer_admission_sha256": sha(output / "extension-observer.json")})
        save(args.output / "run.json", report)
    need(len(report["suites"]) == 29 and {row["suite"] for row in report["suites"]} == set(required),
         "all 29 complete observers are mandatory")
    need(sha(args.output / "inherited27.json") == inherited_sha, "original complete 27 report changed")
    need(all(sha(path) == digest for path, digest in watched.items()), "integration input changed during execution")
    for directory, built in zip((first, second), builds):
        need(sha(directory / "runtime.hepta") == built["source_sha256"] and
             sha(directory / "heptatorch") == built["native_sha256"] and
             all(sha(directory / (unit["name"] + ".o")) == unit["object_sha256"] for unit in built["units"]),
             "an executed native artifact changed")
    report.update(status="SCOPED_PASS", phase="complete", full_candidate_qualified=True,
                  all_suites_same_image=True, inputs_unchanged=True,
                  qualification_scope="All 29 declared finite CPU matrices on this exact source and ELF")
    save(args.output / "run.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--oracle-python", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--observer-output", type=lambda value: Path(value).resolve())
    parser.add_argument("--jobs", choices=(1, 2), type=int, default=1)
    parser.add_argument("--oracle-lock", type=lambda value: Path(value).absolute())
    args = parser.parse_args()
    need(not sys.flags.optimize and not args.output.is_relative_to(REPOSITORY),
         "unoptimized Python and a new output outside the checkout are required")
    args.output.mkdir(parents=True, exist_ok=False)
    args.observer_output = args.observer_output or args.output
    need(not args.observer_output.is_relative_to(REPOSITORY), "observer output must be outside the checkout")
    if args.observer_output != args.output:
        args.observer_output.mkdir(parents=True, exist_ok=False)
    (args.output / "logs").mkdir()
    (args.observer_output / "observers").mkdir()
    reserve = args.output / "failure-reserve.bin"
    with reserve.open("xb") as stream:
        stream.write(b" " * (1 << 20))
        stream.flush()
        os.fsync(stream.fileno())
    try:
        native, observer = [os.statvfs(path) for path in (args.output, args.observer_output)]
        args.initial_free_bytes = native.f_bavail * native.f_frsize
        args.initial_observer_free_bytes = observer.f_bavail * observer.f_frsize
        args.native_filesystem_device = args.output.stat().st_dev
        args.observer_filesystem_device = args.observer_output.stat().st_dev
        args.separate_output_filesystems = args.native_filesystem_device != args.observer_filesystem_device
        args.minimum_native_free_bytes = 512 << 20
        need(args.initial_free_bytes >= args.minimum_native_free_bytes and
             args.initial_observer_free_bytes >= 512 << 20, "at least 512 MiB free per execution filesystem required")
        result = run(args)
        reserve.unlink()
        print(json.dumps({key: result[key] for key in
                         ("status", "functions", "units", "native_sha256", "full_candidate_qualified")}))
    except BaseException:
        raw = (json.dumps({"status": "FAIL", "traceback": traceback.format_exc(),
                           "full_candidate_qualified": False}, indent=2, sort_keys=True) + "\n").encode()
        need(len(raw) <= 1 << 20, "failure exceeds reserved capacity")
        with reserve.open("r+b") as stream:
            stream.write(raw)
            stream.truncate(len(raw))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(reserve, args.output / "failure.json")
        summary = args.output / "run.json"
        if summary.is_file():
            value = json.loads(summary.read_bytes())
            value.update(status="FAIL", full_candidate_qualified=False, failure_sha256=sha(args.output / "failure.json"))
            try:
                save(summary, value)
            except OSError:
                pass
        raise


if __name__ == "__main__":
    main()
