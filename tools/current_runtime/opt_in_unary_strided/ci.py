#!/usr/bin/env python3
"""Cold-build native strided unary code twice and execute the locked oracle."""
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
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def run(args):
    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    compiler = args.prepared_runtime / "inputs/stack-module-compiler"
    linker = args.prepared_runtime / "inputs/generator-session-linker"
    for path, expected in ((parent, PARENT), (compiler, COMPILER), (linker, LINKER)):
        if sha(path) != expected:
            raise ValueError("fixed build input differs: " + str(path))
    inputs = {str(path): sha(path) for path in HERE.iterdir() if path.is_file()}
    stages = []
    environment = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
                   "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}

    def stage(name, command):
        started = time.monotonic()
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        stdout, stderr = (args.output / (name + suffix) for suffix in (".stdout", ".stderr"))
        with stdout.open("xb") as out, stderr.open("xb") as err:
            process = subprocess.run([str(x) for x in command], cwd=REPOSITORY,
                                     env=environment, stdout=out, stderr=err)
        row = {"stage": name, "argv": [str(x) for x in command], "exit_code": process.returncode,
               "seconds": time.monotonic() - started, "stdout_sha256": sha(stdout),
               "stderr_sha256": sha(stderr), "stdout_EOF": True, "stderr_EOF": True}
        stages.append(row)
        save(args.output / "processes.json", stages)
        if process.returncode:
            raise RuntimeError("native unary stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    for name in ("first", "second"):
        output = args.output / name
        command = [sys.executable, "-I", "-S", "-B", HERE / "project.py",
                   "--parent-source", parent, "--output", output]
        if name == "second":
            command += ["--expected-build", args.output / "first/native/build.json"]
        stage(name + "-project", command)
        stage(name + "-build", [sys.executable, "-I", "-S", "-B", HERE.parent / "build.py",
              "--manifest", output / "source/manifest.json", "--source-root", output / "source",
              "--compiler", compiler, "--linker", linker, "--output", output / "native"])
    first = json.loads((args.output / "first/native/build.json").read_bytes())
    second = json.loads((args.output / "second/native/build.json").read_bytes())
    assert first["source_sha256"] == second["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"]
    assert [(u["name"], u["object_sha256"]) for u in first["units"]] == [
        (u["name"], u["object_sha256"]) for u in second["units"]]
    stage("qualify", [args.oracle_python, "-I", "-B", HERE / "qualify.py",
          "--repository", REPOSITORY, "--build", args.output / "first/native",
          "--parent-source", parent, "--install-report", args.install_report,
          "--output", args.output / "qualification"])
    result = json.loads((args.output / "qualification/report.json").read_bytes())
    assert result["status"] == "PASS" and all(result["oracle_checks"].values())
    for path, expected in inputs.items():
        if sha(Path(path)) != expected:
            raise ValueError("executed unary source changed: " + path)
    report = {"schema": "heptatorch.strided-f32-unary-ci.v1", "status": "PASS",
              "source_sha256": first["source_sha256"], "native_sha256": first["native_sha256"],
              "cases": result["cases"], "view_backward_cases": result["view_backward_cases"],
              "two_cold_builds_identical": True, "source_inputs": inputs,
              "qualification_sha256": sha(args.output / "qualification/report.json"),
              "processes": stages, "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "ci.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        result = run(args)
        print(json.dumps({key: result[key] for key in ("status", "cases", "view_backward_cases", "native_sha256")}, sort_keys=True))
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(), "runtime_qualified": False})
        raise


if __name__ == "__main__":
    main()
