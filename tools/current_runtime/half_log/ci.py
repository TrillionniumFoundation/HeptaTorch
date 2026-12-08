#!/usr/bin/env python3
"""Cold-build the preserved predecessor and twice rebuild native strided Half log."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import signal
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
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    os.replace(temporary, path)


def run(a):
    parent = a.prepared_runtime / "candidate/aggregate.hepta"
    compiler = a.prepared_runtime / "inputs/stack-module-compiler"
    linker = a.prepared_runtime / "inputs/generator-session-linker"
    for path, digest in ((parent, PARENT), (compiler, COMPILER), (linker, LINKER)):
        if sha(path) != digest:
            raise ValueError("fixed input differs: " + str(path))
    watched = {str(path): sha(path) for path in HERE.iterdir() if path.is_file()}
    for relative, digest in json.loads((HERE / "source-contract.json").read_bytes())["inputs"].items():
        watched[str(HERE.parent / relative)] = digest
    for relative in ("unified_cpu/qualify.py", "opt_in_integral_prod/qualify.py", "opt_in_count_nonzero/qualify.py",
                     "opt_in_count_nonzero/lifecycle.py", "opt_in_round_rne/qualify.py",
                     "opt_in_half_strided_view/qualify.py", "half_view_unary/cases.py", "partition.py", "build.py"):
        watched[str(HERE.parent / relative)] = sha(HERE.parent / relative)
    for path in (parent, compiler, linker, a.install_report,
                 REPOSITORY / "tests/half_logical/native.py",
                 REPOSITORY / "tests/integer_tensor_review/wire/protocol.py"):
        watched[str(path)] = sha(path)
    env = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    core = [sys.executable, "-I", "-S", "-B"]
    processes = []

    def stage(name, argv):
        argv = [str(x) for x in argv]
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        stdout, stderr = [a.output / (name + suffix) for suffix in (".stdout", ".stderr")]
        start = time.monotonic()
        timed_out = False
        with stdout.open("xb") as out, stderr.open("xb") as err:
            result = subprocess.Popen(argv, cwd=REPOSITORY, env=env, stdout=out, stderr=err,
                                      start_new_session=True)
            try:
                result.wait(timeout=1800)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(result.pid, signal.SIGTERM)
                try:
                    result.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(result.pid, signal.SIGKILL)
                    result.wait()
        processes.append({"name": name, "argv": argv, "exit_code": result.returncode,
                          "seconds": time.monotonic() - start, "timed_out": timed_out,
                          "stdout_EOF": True, "stderr_EOF": True,
                          "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)})
        save(a.output / "processes.json", processes)
        if result.returncode or timed_out:
            raise RuntimeError("stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    stage("source-controls", [*core, HERE / "source_controls.py", "--parent-source", parent,
                              "--output", a.output / "source-controls.json"])
    stage("predecessor-project", [*core, HERE / "project.py", "--parent-source", parent,
                                  "--predecessor", "--output", a.output / "predecessor"])
    stage("predecessor-build", [*core, HERE.parent / "build.py",
                                "--manifest", a.output / "predecessor/source/manifest.json",
                                "--source-root", a.output / "predecessor/source", "--compiler", compiler,
                                "--linker", linker, "--output", a.output / "predecessor/native"])
    for label in ("first", "second"):
        destination = a.output / label
        command = [*core, HERE / "project.py", "--parent-source", parent, "--output", destination]
        if label == "second":
            command += ["--expected-build", a.output / "first/native/build.json"]
        stage(label + "-project", command)
        stage(label + "-build", [*core, HERE.parent / "build.py", "--manifest", destination / "source/manifest.json",
                                "--source-root", destination / "source", "--compiler", compiler, "--linker", linker,
                                "--output", destination / "native"])
    stage("qualify", [a.oracle_python, "-I", "-B", HERE / "qualify.py", "--parent-source", parent,
                      "--build", a.output / "first/native", "--second-build", a.output / "second/native",
                      "--predecessor-build", a.output / "predecessor/native",
                      "--install-report", a.install_report, "--output", a.output / "qualification"])
    result = json.loads((a.output / "qualification/result.json").read_bytes())
    builds = [json.loads((a.output / label / "native/build.json").read_bytes()) for label in ("first", "second")]
    if not all(b["status"] == "PASS_NATIVE_BUILD_ONLY" and b["functions"] == 901 and len(b["units"]) == 17
               for b in builds):
        raise ValueError("two complete901-function cold builds and all17 native units are required")
    if (result["status"] != "SCOPED_PASS" or result["case_count"] != 844 or result["different_cases"] != 0 or
            len(result["mutation_controls"]) != 2 or len(result["resource_controls"]) != 2 or
            len(result["non_half_fallbacks"]) != 2 or len(result["transports"]) != 7 or
            result["legacy_case_count"] != 72 or result["legacy_accepted"] != 0 or result["legacy_refused"] != 72 or
            len(result["budget_controls"]) != 2 or
            not result["two_cold_builds_identical"] or len(result["oracle_checks"]) != 11 or
            not all(result["oracle_checks"].values())):
        raise ValueError("incomplete native Half log qualification")
    census = result["actual_input_encoding_census"]
    if len(census) != 6 or not all(row["each_encoding_once"] and row["unique_encodings"] == 65536 for row in census):
        raise ValueError("incomplete observed encoding census")
    expected_paths = {"all-encodings-vector", "all-encodings-scalar", "all-encodings-31-element-tails"}
    for dtype in (5,6):
        rows = [r for r in result["cases"] if r["dtype"] == dtype]
        if {r["geometry"]["name"] for r in rows if r["geometry"]["name"] in expected_paths} != expected_paths:
            raise ValueError("missing exhaustive path")
        for path in ("all-encodings-vector", "all-encodings-scalar"):
            selected = [r for r in rows if r["geometry"]["name"] == path]
            if (sum(r["elements"] for r in selected) != 65536 or
                    {r["geometry"]["all_words_start"] for r in selected} != {0,32768}):
                raise ValueError("incomplete 16-bit encoding census")
        tails = [r for r in rows if r["geometry"]["name"] == "all-encodings-31-element-tails"]
        if len(tails) != 1 or tails[0]["elements"] != 65565 or tails[0]["geometry"]["strides"] != [32,1]:
            raise ValueError("incomplete scalar-tail encoding census")
    if result["elements"] != 968310 or result["mathematical_reference_checked"] < 900000:
        raise ValueError("incomplete numerical reference corpus")
    if not all(all(row.values()) for row in result["mathematical_self_checks"].values()):
        raise ValueError("independent mathematical self-check failed")
    for path, digest in watched.items():
        if sha(Path(path)) != digest:
            raise ValueError("executed input changed: " + path)
    report = {"schema": "heptatorch.half-log-ci.v1", "status": "PASS",
              "source_sha256": result["source_sha256"], "native_sha256": result["native_sha256"],
              "case_count": result["case_count"], "different_cases": result["different_cases"],
              "elements": result["elements"], "protocol_frames": result["protocol_frames"],
              "mathematical_reference_checked": result["mathematical_reference_checked"],
              "torch_mathematical_difference_count": result["torch_mathematical_difference_count"],
              "complete_encodings_per_dtype_per_path": 65536, "exhaustive_paths": result["exhaustive_paths"],
              "mutation_controls": 2, "resource_controls": 2, "non_half_fallbacks": 2,
              "legacy_cases": 72, "legacy_accepted": 0, "legacy_refused": 72, "budget_controls": 2,
              "two_cold_builds_identical": True, "qualification_sha256": sha(a.output / "qualification/result.json"),
              "source_inputs": watched, "processes": processes,
              "functions": 901, "native_objects": 17, "predecessor_functions": 898,
              "qualification_scope": "Native Half log finite matrix on the exact901 source and ELF",
              "inherited27_reexecuted": False,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(a.output / "ci.json", report)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        p.add_argument("--" + name, type=lambda x: Path(x).absolute(), required=True)
    a = p.parse_args()
    if sys.flags.optimize or a.output.is_relative_to(REPOSITORY):
        raise ValueError("unoptimized Python and a new output outside the checkout are required")
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        result = run(a)
        print(json.dumps({key: result[key] for key in ("status", "case_count", "different_cases", "native_sha256")}))
    except BaseException:
        save(a.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
