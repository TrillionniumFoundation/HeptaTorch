#!/usr/bin/env python3
"""Cold-build and qualify native Bool/I64 reciprocal on one exact 901-function image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PARENT = "bfee021ec49bd3032845f04cf5d89176160e9c7b38904bb9520b1b2fbaedbc23"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    temporary = path.with_name(path.name + ".pending")
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
    os.replace(temporary, path)


def run(a):
    compiler = a.prepared_runtime / "inputs/stack-module-compiler"
    linker = a.prepared_runtime / "inputs/generator-session-linker"
    parent = a.parent_build / "runtime.hepta"
    for path, digest in ((parent, PARENT), (compiler, COMPILER), (linker, LINKER)):
        if sha(path) != digest:
            raise ValueError("fixed input changed: " + str(path))
    if shutil.disk_usage(a.output).free < 384 * 1024 * 1024:
        raise ValueError("at least 384 MiB free output capacity required before native build")
    watched = {str(path): sha(path) for path in HERE.iterdir()
               if path.is_file() and path.suffix in (".py", ".json", ".hepta")}
    for path in (parent, compiler, linker, a.install_report, HERE.parent / "build.py", HERE.parent / "partition.py"):
        watched[str(path)] = sha(path)
    env = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    core = [sys.executable, "-I", "-S", "-B"]
    processes = []

    def stage(name, argv):
        argv = [str(item) for item in argv]
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        stdout, stderr = (a.output / (name + suffix) for suffix in (".stdout", ".stderr"))
        start = time.monotonic()
        with stdout.open("xb") as out, stderr.open("xb") as err:
            proc = subprocess.run(argv, cwd=REPO, env=env, stdout=out, stderr=err)
        processes.append({"name": name, "argv": argv, "exit_code": proc.returncode,
                          "seconds": time.monotonic() - start, "stdout_EOF": True, "stderr_EOF": True,
                          "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)})
        save(a.output / "processes.json", processes)
        if proc.returncode:
            raise RuntimeError("stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    stage("oracle-entry", [a.oracle_python, "-I", "-B", "-c",
          "import sys,torch,json; from pathlib import Path; "
          "assert sys.prefix != sys.base_prefix; "
          "assert Path(torch.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()); "
          "assert torch.__version__ == '2.15.0+cpu'; "
          "print(json.dumps({'executable':sys.executable,'torch':torch.__version__,'prefix':sys.prefix}))"])
    stage("source-controls", [*core, HERE / "source_controls.py", "--parent-source", parent,
                              "--output", a.output / "source-controls.json"])
    for label in ("first", "second"):
        directory = a.output / label
        command = [*core, HERE / "project.py", "--parent-source", parent, "--output", directory]
        if label == "second":
            command += ["--expected-build", a.output / "first/native/build.json"]
        stage(label + "-projection", command)
        stage(label + "-build", [*core, HERE.parent / "build.py", "--manifest", directory / "source/manifest.json",
                                  "--source-root", directory / "source", "--compiler", compiler,
                                  "--linker", linker, "--output", directory / "native"])
    stage("qualify", [a.oracle_python, "-I", "-B", HERE / "qualify.py", "--parent-source", parent,
                      "--parent-build", a.parent_build, "--build", a.output / "first/native",
                      "--second-build", a.output / "second/native", "--install-report", a.install_report,
                      "--output", a.output / "qualification"])
    result = json.loads((a.output / "qualification/result.json").read_bytes())
    if (result["status"] != "SCOPED_PASS" or result["case_count"] != 256 or result["parent_refusals"] != 256
            or result["elements"] != 107103 or len(result["constructor_refusals"]) != 1
            or len(result["mutation_controls"]) != 2 or len(result["resource_controls"]) != 2
            or not result["two_cold_builds_identical"] or len(result["oracle_checks"]) != 11
            or not all(result["oracle_checks"].values()) or not result["mathematical_reference_exact"]):
        raise ValueError("incomplete native integral reciprocal qualification")
    for path, digest in watched.items():
        if sha(Path(path)) != digest:
            raise ValueError("executed input changed: " + path)
    report = {"schema": "heptatorch.integral-reciprocal-ci.v1", "status": "SCOPED_PASS",
              "source_sha256": result["source_sha256"], "native_sha256": result["native_sha256"],
              "case_count": result["case_count"], "elements": result["elements"],
              "protocol_frames": result["protocol_frames"], "parent_refusals": result["parent_refusals"],
              "objects": result["objects"], "functions": result["functions"],
              "two_cold_builds_identical": True, "oracle_checks": result["oracle_checks"],
              "qualification_sha256": sha(a.output / "qualification/result.json"),
              "source_inputs": watched, "processes": processes,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(a.output / "ci.json", report)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build", "prepared-runtime", "oracle-python", "install-report", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = p.parse_args()
    if sys.flags.optimize or a.output.is_relative_to(REPO):
        raise ValueError("unoptimized Python and new output outside the checkout required")
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        result = run(a)
        print(json.dumps({key: result[key] for key in ("status", "case_count", "elements", "native_sha256")}))
    except BaseException:
        save(a.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise
