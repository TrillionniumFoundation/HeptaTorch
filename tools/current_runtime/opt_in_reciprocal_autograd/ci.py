#!/usr/bin/env python3
"""Build reciprocal differentiation twice and execute the locked Torch corpus."""
import argparse
from contextlib import nullcontext
import fcntl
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
    temporary = path.with_name(path.name + ".pending")
    try:
        with temporary.open("w") as stream:
            stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def run(args):
    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    compiler = args.prepared_runtime / "inputs/stack-module-compiler"
    linker = args.prepared_runtime / "inputs/generator-session-linker"
    for path, expected in ((parent, PARENT), (compiler, COMPILER), (linker, LINKER)):
        if sha(path) != expected:
            raise ValueError("fixed build input differs: " + str(path))
    source_directories = (HERE, HERE.parent / "native_gradient_layout")
    inputs = {str(path): sha(path) for directory in source_directories
              for path in directory.iterdir() if path.is_file()}
    stages = []
    environment = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
                   "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}

    def stage(name, command, oracle=False):
        started = time.monotonic()
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        stdout, stderr = (args.output / (name + suffix) for suffix in (".stdout", ".stderr"))
        lock = args.oracle_lock.open("a+b") if oracle and args.oracle_lock else nullcontext()
        with lock as held:
            if held is not None:
                fcntl.flock(held.fileno(), fcntl.LOCK_EX)
            with stdout.open("xb") as out, stderr.open("xb") as err:
                process = subprocess.run([str(x) for x in command], cwd=REPOSITORY,
                                         env=environment, stdout=out, stderr=err)
        row = {"stage": name, "argv": [str(x) for x in command], "exit_code": process.returncode,
               "seconds": time.monotonic() - started, "stdout_sha256": sha(stdout),
               "stderr_sha256": sha(stderr), "stdout_EOF": True, "stderr_EOF": True}
        stages.append(row)
        save(args.output / "processes.json", stages)
        if process.returncode:
            raise RuntimeError("native reciprocal stage failed: " + name + "\n" + stderr.read_text()[-8000:])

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
    reports = {}
    for name, script, filename in (("autograd", "qualify.py", "qualification.json"),
                                   ("strided", "strided.py", "report.json"),
                                   ("seed-layouts", "seed_layouts.py", "qualification.json")):
        command = [args.oracle_python, "-I", "-B", HERE / script,
                   "--repository", REPOSITORY, "--build", args.output / "first/native",
                   "--parent-source", parent, "--install-report", args.install_report,
                   "--output", args.output / name]
        if name in ("autograd", "strided"):
            command += ["--parent-build", args.prepared_runtime / "candidate/native"]
        stage(name, command, oracle=True)
        report_path = args.output / name / filename
        report = json.loads(report_path.read_bytes())
        assert report["status"] in ("PASS", "SCOPED_PASS") and all(report["oracle_checks"].values())
        assert report["source_sha256"] == first["source_sha256"]
        assert report["native_sha256"] == first["native_sha256"]
        reports[name] = {"report_sha256": sha(report_path), "report": report}
    for path, expected in inputs.items():
        if sha(Path(path)) != expected:
            raise ValueError("executed reciprocal source changed: " + path)
    report = {"schema": "heptatorch.reciprocal-f32-autograd-ci.v1", "status": "SCOPED_PASS",
              "source_sha256": first["source_sha256"], "native_sha256": first["native_sha256"],
              "functions": first["functions"], "two_cold_builds_identical": True,
              "source_inputs": inputs, "qualifications": reports, "processes": stages,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "ci.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--oracle-lock", type=lambda value: Path(value).absolute())
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    reserve = args.output / ".termination-reserve"
    try:
        with reserve.open("xb") as stream:
            stream.write(bytes(1 << 20))
            stream.flush()
            os.fsync(stream.fileno())
        result = run(args)
        reserve.unlink()
        print(json.dumps({key: result[key] for key in ("status", "functions", "native_sha256")}, sort_keys=True))
    except BaseException:
        reserve.unlink(missing_ok=True)
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(), "runtime_qualified": False})
        raise


if __name__ == "__main__":
    main()
