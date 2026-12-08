#!/usr/bin/env python3
"""Cold-build native F32 parameterized LeakyReLU twice and execute its locked qualification."""
import argparse
from contextlib import nullcontext
import fcntl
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
REPOSITORY = HERE.parents[2]
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    temporary = path.with_name(path.name + ".pending")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    os.replace(temporary, path)


def run(args):
    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    compiler = args.prepared_runtime / "inputs/stack-module-compiler"
    linker = args.prepared_runtime / "inputs/generator-session-linker"
    for path, expected in ((parent, PARENT), (compiler, COMPILER), (linker, LINKER)):
        if sha(path) != expected:
            raise ValueError("fixed parameterized LeakyReLU build input differs: " + str(path))
    watched = {str(path): sha(path) for path in HERE.iterdir() if path.is_file()}
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    for relative, digest in contract["inputs"].items():
        watched[str(HERE.parent / relative)] = digest
    for relative, digest in contract["repository_inputs"].items():
        watched[str(REPOSITORY / relative)] = digest
    for path in (parent, compiler, linker, args.install_report):
        watched[str(path)] = sha(path)
    processes = []
    environment = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
                   "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    core = [sys.executable, "-I", "-S", "-B"]

    def stage(name, command, oracle=False):
        command = [str(part) for part in command]
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        stdout, stderr = [args.output / (name + suffix) for suffix in (".stdout", ".stderr")]
        started = time.monotonic()
        process_timeout = 3600 if name == "qualify" else 1800
        timed_out = False
        lock = args.oracle_lock.open("a+b") if oracle and args.oracle_lock else nullcontext()
        with lock as held:
            if held is not None:
                fcntl.flock(held.fileno(), fcntl.LOCK_EX)
            with stdout.open("xb") as out, stderr.open("xb") as err:
                process = subprocess.Popen(command, cwd=REPOSITORY, env=environment,
                                           stdout=out, stderr=err, start_new_session=True)
                try:
                    process.wait(timeout=process_timeout)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait()
        processes.append({"stage": name, "argv": command, "exit_code": process.returncode,
                          "seconds": time.monotonic() - started, "timed_out": timed_out,
                          "process_timeout_seconds": process_timeout,
                          "stdout_EOF": True, "stderr_EOF": True,
                          "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)})
        save(args.output / "processes.json", processes)
        if process.returncode or timed_out:
            raise RuntimeError("native parameterized LeakyReLU stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    stage("source-controls", [*core, HERE / "source_controls.py", "--parent-source", parent,
                              "--output", args.output / "source-controls.json"])
    for label in ("predecessor", "first", "second"):
        destination = args.output / label
        command = [*core, HERE / "project.py", "--parent-source", parent, "--output", destination]
        if label == "predecessor":
            command += ["--predecessor"]
        elif label == "second":
            command += ["--expected-build", args.output / "first/native/build.json"]
        stage(label + "-project", command)
        stage(label + "-build", [*core, HERE.parent / "build.py",
                                "--manifest", destination / "source/manifest.json",
                                "--source-root", destination / "source", "--compiler", compiler,
                                "--linker", linker, "--output", destination / "native"])
    builds = [json.loads((args.output / label / "native/build.json").read_bytes()) for label in ("first", "second")]
    if not all(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 933 and len(build["units"]) == 17
               for build in builds):
        raise ValueError("two complete933-function builds with 17 native objects are required")
    first, second = builds
    if (first["source_sha256"] != second["source_sha256"] or
            first["native_sha256"] != second["native_sha256"] or
            [(row["name"], row["object_sha256"]) for row in first["units"]] !=
            [(row["name"], row["object_sha256"]) for row in second["units"]]):
        raise ValueError("two parameterized LeakyReLU cold builds differ")
    stage("qualify", [args.oracle_python, "-I", "-B", HERE / "qualify.py", "--repository", REPOSITORY,
                      "--parent-source", parent, "--build", args.output / "first/native",
                      "--predecessor-build", args.output / "predecessor/native",
                      "--second-build", args.output / "second/native",
                      "--install-report", args.install_report, "--output", args.output / "qualification"], oracle=True)
    report_path = args.output / "qualification/report.json"
    result = json.loads(report_path.read_bytes())
    expected_cases = {
    "cases": 9672, "view_backward_cases": 732, "direct_leaf_cases": 8320,
    "backward_cases": 4730, "backward_attempts": 4730,
    "forward_refusals": 996, "backward_refusals": 0,
    "retained_view_gradient_cases": 732, "slope_direct_cases": 7584,
    "slope_view_cases": 384, "slope_words": 48, "geometry_count": 101,
    "resource_controls": 8, "predecessor_refusals": 8,
}
    expected_controls = {
    "preserved-round-opcode27": 4, "preserved-leaky-selector65537": 2,
    "preserved-fixed-activations": 4, "preserved-parameterized-hardtanh": 4,
    "request-local-slope-word": 2, "forward-error-atomic-rollback": 6,
    "saved-version": 4, "retained-input-and-strided-seeds": 4,
    "fanout-owned-contributions": 1, "composed-and-mutated-output": 2,
    "unsupported-dtype": 20, "noncanonical-operation-word": 4,
    "stale-handle": 4, "actual-allocation-refusal": 8,
    "predecessor-refusal": 8, "predecessor-terminal": 1,
}
    if (result["status"] != "PASS" or
            {key: result[key] for key in expected_cases} != expected_cases or
            len(result["kinds"]) != 4 or len(result["oracle_checks"]) != 11 or
            not all(result["oracle_checks"].values()) or
            result["source_sha256"] != first["source_sha256"] or result["native_sha256"] != first["native_sha256"]):
        raise ValueError("incomplete native parameterized LeakyReLU qualification")
    control_counts = {}
    for row in result["controls"]:
        control_counts[row["name"]] = control_counts.get(row["name"], 0) + 1
    if control_counts != expected_controls or result["control_counts"] != expected_controls:
        raise ValueError("incomplete parameterized LeakyReLU protocol and ownership controls")
    source_controls = json.loads((args.output / "source-controls.json").read_bytes())
    if source_controls["status"] != "PASS_SOURCE_CONTROLS_ONLY" or source_controls["controls"] != 101:
        raise ValueError("complete parameterized LeakyReLU source controls required")
    for path, digest in watched.items():
        if sha(Path(path)) != digest:
            raise ValueError("executed parameterized LeakyReLU input changed: " + path)
    report = {"schema": "heptatorch.parameterized-leaky-relu-f32-ci.v1", "status": "PASS",
              "source_sha256": first["source_sha256"], "native_sha256": first["native_sha256"],
              "functions": 933, "native_objects": 17, "two_cold_builds_identical": True,
              "cases": result["cases"], "backward_cases": result["backward_cases"],
              "controls": control_counts, "source_controls": 101, "runtime_controls": 78,
              "qualification_sha256": sha(report_path),
              "source_inputs": watched, "processes": processes,
              "inherited31_reexecuted": False, "canonical_credit": False,
              "full_pytorch_rewrite_complete": False}
    save(args.output / "ci.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--oracle-lock", type=lambda value: Path(value).absolute())
    args = parser.parse_args()
    if sys.flags.optimize or args.output.is_relative_to(REPOSITORY):
        raise ValueError("unoptimized Python and a new output outside the checkout are required")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        result = run(args)
        print(json.dumps({key: result[key] for key in ("status", "cases", "backward_cases", "native_sha256")}))
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(), "runtime_qualified": False})
        raise


if __name__ == "__main__":
    main()
