#!/usr/bin/env python3
"""Cold-build and qualify Half direct views, square and reciprocal together."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT_IMAGE = "efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4"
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
    parent_image = a.prepared_runtime / "candidate/native/heptatorch"
    compiler = a.prepared_runtime / "inputs/stack-module-compiler"
    linker = a.prepared_runtime / "inputs/generator-session-linker"
    fixed = ((parent, PARENT), (parent_image, PARENT_IMAGE), (compiler, COMPILER), (linker, LINKER))
    for path, digest in fixed:
        if sha(path) != digest:
            raise ValueError("fixed composition input differs: " + str(path))
    watched = {str(p): sha(p) for p in HERE.iterdir() if p.is_file()}
    for relative, digest in json.loads((HERE / "source-contract.json").read_bytes())["inputs"].items():
        watched[str(HERE.parent / relative)] = digest
    for relative in ("opt_in_half_reciprocal/qualify.py", "opt_in_half_reciprocal/reference.py",
                     "opt_in_half_square/qualify.py", "opt_in_half_strided_view/qualify.py",
                     "opt_in_integral_prod/qualify.py", "opt_in_count_nonzero/qualify.py",
                     "opt_in_count_nonzero/lifecycle.py", "opt_in_round_rne/qualify.py",
                     "partition.py", "build.py"):
        watched[str(HERE.parent / relative)] = sha(HERE.parent / relative)
    watched.update({str(path): digest for path, digest in fixed})
    env = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    core = [sys.executable, "-I", "-S", "-B"]
    processes = []

    def stage(name, argv):
        argv = [str(x) for x in argv]
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        stdout, stderr = [a.output / (name + suffix) for suffix in (".stdout", ".stderr")]
        started = time.monotonic()
        with stdout.open("xb") as out, stderr.open("xb") as err:
            result = subprocess.run(argv, cwd=REPOSITORY, env=env, stdout=out, stderr=err)
        record = {"name": name, "argv": argv, "exit_code": result.returncode,
                  "seconds": time.monotonic() - started, "stdout_EOF": True, "stderr_EOF": True,
                  "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)}
        processes.append(record)
        save(a.output / "processes.json", processes)
        if result.returncode:
            raise RuntimeError("composition stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    stage("source-controls", [*core, HERE / "source_controls.py", "--parent-source", parent,
                              "--output", a.output / "source-controls.json"])
    for label in ("first", "second"):
        destination = a.output / label
        argv = [*core, HERE / "project.py", "--parent-source", parent, "--output", destination]
        if label == "second":
            argv += ["--expected-build", a.output / "first/native/build.json"]
        stage(label + "-project", argv)
        stage(label + "-build", [*core, HERE.parent / "build.py", "--manifest", destination / "source/manifest.json",
                                "--source-root", destination / "source", "--compiler", compiler, "--linker", linker,
                                "--output", destination / "native"])
    stage("qualify", [a.oracle_python, "-I", "-B", HERE / "qualify.py", "--parent", parent_image,
                      "--parent-source", parent, "--build", a.output / "first/native",
                      "--second-build", a.output / "second/native", "--install-report", a.install_report,
                      "--output", a.output / "qualification"])
    result = json.loads((a.output / "qualification/result.json").read_bytes())
    if (result["status"] != "SCOPED_PASS" or result["case_count"] != 844 or
            len(result["mutation_controls"]) != 4 or len(result["resource_controls"]) != 4 or
            len(result["transports"]) != 12 or not all(result["oracle_checks"].values())):
        raise ValueError("incomplete Half view arithmetic qualification")
    for path, digest in watched.items():
        if sha(Path(path)) != digest:
            raise ValueError("executed composition input changed: " + path)
    report = {"schema": "heptatorch.half-view-arithmetic-ci.v1", "status": "PASS",
              "source_sha256": result["source_sha256"], "native_sha256": result["native_sha256"],
              "case_count": result["case_count"], "elements": result["elements"],
              "protocol_frames": result["protocol_frames"], "mutation_controls": 4, "resource_controls": 4,
              "two_cold_builds_identical": True, "source_inputs": watched, "processes": processes,
              "qualification_sha256": sha(a.output / "qualification/result.json"),
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(a.output / "ci.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda x: Path(x).absolute(), required=True)
    args = parser.parse_args()
    if sys.flags.optimize or args.output.is_relative_to(REPOSITORY):
        raise ValueError("unoptimized Python and a new output outside the checkout are required")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        report = run(args)
        print(json.dumps({key: report[key] for key in ("status", "case_count", "elements", "native_sha256")}))
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
