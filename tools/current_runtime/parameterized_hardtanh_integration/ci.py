#!/usr/bin/env python3
"""Run all30 inherited matrices and parameterized Hardtanh on one cold image."""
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
REPOSITORY = RUNTIME.parents[1]
EXPECTED_CASES = 3160
EXPECTED_METRICS = {'view_backward_cases': 564, 'direct_leaf_cases': 2176, 'backward_cases': 1784, 'backward_attempts': 1828, 'forward_refusals': 288, 'backward_refusals': 44, 'retained_view_gradient_cases': 564, 'bound_direct_cases': 1440, 'delayed_view_cases': 16, 'bound_pairs': 40, 'geometry_count': 101, 'resource_controls': 8, 'predecessor_refusals': 8}
EXPECTED_CONTROLS = {'preserved-round-opcode27': 4, 'preserved-leaky-selector65537': 2, 'preserved-fixed-activations': 4, 'request-local-parameter-words': 2, 'forward-error-atomic-rollback': 4, 'backward-error-atomic-recovery': 2, 'saved-version': 4, 'retained-input-and-strided-seeds': 4, 'fanout-owned-contributions': 1, 'composed-and-mutated-output': 2, 'unsupported-dtype': 20, 'noncanonical-operation-word': 4, 'stale-handle': 4, 'actual-allocation-refusal': 8, 'predecessor-refusal': 8, 'predecessor-terminal': 1}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(name):
    path = HERE / (name + ".py")
    spec = importlib.util.spec_from_file_location("clamp_integration_" + name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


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
    need(isinstance(EXPECTED_CASES, int) and EXPECTED_CASES > 0
         and EXPECTED_METRICS and EXPECTED_CONTROLS,
         "the complete parameterized Hardtanh observer inventory must be finalized before execution")
    projection = load("project")
    watched = projection.input_inventory()
    report = {"schema": "heptatorch.parameterized-hardtanh-integration.v1", "status": "RUNNING",
              "phase": "inherited30", "functions": projection.FUNCTIONS,
              "full_candidate_qualified": False, "suites": [], "processes": [],
              "source_inputs": watched, "canonical_credit": False,
              "full_pytorch_rewrite_complete": False}
    save(args.output / "run.json", report)
    original = load("inherited30").run(args)
    need(original["status"] == "SCOPED_PASS" and original["full_candidate_qualified"]
         and original["all_suites_same_image"] and len(original["suites"]) == 30
         and original["functions"] == projection.FUNCTIONS,
         "all30 inherited matrices must actually pass on the complete new image")
    inherited_path = args.output / "inherited30.json"
    inherited_sha = sha(inherited_path)
    first, second = [args.output / name / "native" for name in ("first", "second")]
    builds = [json.loads((directory / "build.json").read_bytes()) for directory in (first, second)]
    need(all(b["functions"] == projection.FUNCTIONS and len(b["units"]) == 17
             and b["status"] == "PASS_NATIVE_BUILD_ONLY" for b in builds),
         "both complete native builds are required")
    need(builds[0]["units"] == builds[1]["units"]
         and builds[0]["source_sha256"] == builds[1]["source_sha256"] == original["source_sha256"]
         and builds[0]["native_sha256"] == builds[1]["native_sha256"] == original["native_sha256"],
         "all object, source and ELF identities must match")
    report.update(phase="parameterized-hardtanh-f32", suites=original["suites"],
                  inherited30_report_sha256=inherited_sha, units=17,
                  source_sha256=original["source_sha256"], native_sha256=original["native_sha256"],
                  two_cold_builds_identical=True)
    save(args.output / "run.json", report)
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")

    def stage(name, command, oracle=False):
        argv = [str(item) for item in command]
        stdout, stderr = [args.output / "logs" / (name + suffix) for suffix in (".stdout", ".stderr")]
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        started, timed_out = time.monotonic(), False
        lock = args.oracle_lock.open("a+b") if oracle and args.oracle_lock else nullcontext()
        with lock as held:
            if held is not None:
                fcntl.flock(held.fileno(), fcntl.LOCK_EX)
            with stdout.open("xb") as out, stderr.open("xb") as err:
                child = subprocess.Popen(argv, cwd=REPOSITORY, env=environment, stdout=out,
                                         stderr=err, start_new_session=True)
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
               "timed_out": timed_out, "seconds": time.monotonic() - started,
               "stdout_EOF": True, "stderr_EOF": True,
               "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)}
        save(args.output / "logs" / (name + ".process.json"), row)
        report["processes"].append(row)
        save(args.output / "run.json", report)
        need(child.returncode == 0 and not timed_out,
             "parameterized Hardtanh integration stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    core = [sys.executable, "-I", "-S", "-B"]
    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    predecessor = args.output / "parameterized-predecessor919"
    stage("parameterized-predecessor-project", [*core, RUNTIME / "clamp_activations_f32/project.py",
          "--parent-source", parent, "--output", predecessor])
    stage("parameterized-predecessor-build", [*core, RUNTIME / "build.py", "--manifest", predecessor / "source/manifest.json",
          "--source-root", predecessor / "source", "--compiler", args.prepared_runtime / "inputs/stack-module-compiler",
          "--linker", args.prepared_runtime / "inputs/generator-session-linker", "--output", predecessor / "native"])
    output = args.observer_output / "observers/parameterized-hardtanh-f32"
    stage("observe-parameterized-hardtanh-f32", [args.oracle_python, "-I", "-B",
          RUNTIME / "parameterized_hardtanh_f32/qualify.py", "--repository", REPOSITORY,
          "--parent-source", parent, "--build", first, "--second-build", second,
          "--predecessor-build", predecessor / "native", "--install-report", args.install_report,
          "--output", output], oracle=True)
    result_path = output / "report.json"
    result = json.loads(result_path.read_bytes())
    need(result["status"] == "PASS" and result["cases"] == EXPECTED_CASES
         and all(result.get(key) == value for key, value in EXPECTED_METRICS.items())
         and result["source_sha256"] == report["source_sha256"]
         and result["native_sha256"] == report["native_sha256"]
         and result["native_executed"] and result["pytorch_executed"] and result["all_inputs_unchanged"],
         "the complete parameterized Hardtanh matrix must pass on the shared new image")
    need(len(result["oracle_checks"]) == 11 and all(v is True for v in result["oracle_checks"].values()),
         "all eleven locked oracle identity checks are required")
    control_counts = {}
    for row in result["controls"]:
        control_counts[row["name"]] = control_counts.get(row["name"], 0) + 1
    need(control_counts == EXPECTED_CONTROLS,
         "all fixed parameterized Hardtanh protocol, preserved-operation, ownership and allocation controls are required")
    report["suites"].append({"suite": "parameterized-hardtanh-f32", "status": "SCOPED_PASS",
                            "cases": result["cases"], "source_sha256": report["source_sha256"],
                            "native_sha256": report["native_sha256"], "report_sha256": sha(result_path)})
    need(len(report["suites"]) == len({row["suite"] for row in report["suites"]}) == 31,
         "all31 distinct complete matrices are required")
    need(sha(inherited_path) == inherited_sha and all(sha(path) == digest for path, digest in watched.items()),
         "an inherited report or executed source input changed")
    for directory, built in zip((first, second), builds):
        need(sha(directory / "runtime.hepta") == built["source_sha256"]
             and sha(directory / "heptatorch") == built["native_sha256"]
             and all(sha(directory / (unit["name"] + ".o")) == unit["object_sha256"] for unit in built["units"]),
             "an executed application artifact changed")
    report.update(status="SCOPED_PASS", phase="complete", full_candidate_qualified=True,
                  all_suites_same_image=True, inputs_unchanged=True,
                  qualification_scope="All31 declared finite CPU matrices on this exact source and ELF")
    save(args.output / "run.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--oracle-python", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--observer-output", type=lambda value: Path(value).resolve())
    parser.add_argument("--oracle-lock", type=lambda value: Path(value).absolute())
    parser.add_argument("--jobs", choices=(1, 2), type=int, default=1)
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
        need(args.initial_free_bytes >= args.minimum_native_free_bytes
             and args.initial_observer_free_bytes >= 512 << 20, "at least512 MiB free per execution filesystem required")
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
        path = args.output / "run.json"
        if path.is_file():
            value = json.loads(path.read_bytes())
            value.update(status="FAIL", full_candidate_qualified=False, failure_sha256=sha(args.output / "failure.json"))
            try:
                save(path, value)
            except OSError:
                pass
        raise


if __name__ == "__main__":
    main()
