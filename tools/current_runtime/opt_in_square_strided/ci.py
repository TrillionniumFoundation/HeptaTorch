#!/usr/bin/env python3
"""Cold-build the square parent and two candidates, then execute locked Torch."""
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
    temporary = path.with_name(path.name + ".tmp-" + str(os.getpid()))
    try:
        with temporary.open("x") as stream:
            stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def run(args):
    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    compiler = args.prepared_runtime / "inputs/stack-module-compiler"
    linker = args.prepared_runtime / "inputs/generator-session-linker"
    for path, expected in ((parent, PARENT), (compiler, COMPILER), (linker, LINKER)):
        if sha(path) != expected:
            raise ValueError("fixed build input differs: " + str(path))
    source_directories = (HERE, HERE.parent / "native_gradient_layout",
                          HERE.parent / "opt_in_unary_strided", HERE.parent / "opt_in_sign_frac_autograd")
    inputs = {str(path): sha(path) for directory in source_directories
              for path in directory.iterdir() if path.is_file() and path.suffix in (".py", ".json", ".hepta")}
    for path in (parent, compiler, linker, args.install_report, HERE.parent / "build.py", HERE.parent / "partition.py"):
        inputs[str(path)] = sha(path)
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
            raise RuntimeError("native strided square stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    parent_output = args.output / "parent"
    stage("parent-project", [sys.executable, "-I", "-S", "-B",
          HERE.parent / "opt_in_unary_strided/project.py", "--parent-source", parent,
          "--output", parent_output])
    stage("parent-build", [sys.executable, "-I", "-S", "-B", HERE.parent / "build.py",
          "--manifest", parent_output / "source/manifest.json", "--source-root", parent_output / "source",
          "--compiler", compiler, "--linker", linker, "--output", parent_output / "native"])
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
    assert first["functions"] == second["functions"]
    assert [(u["name"], u["object_sha256"]) for u in first["units"]] == [
        (u["name"], u["object_sha256"]) for u in second["units"]]
    stage("qualify", [args.oracle_python, "-I", "-B", HERE / "qualify.py",
          "--repository", REPOSITORY, "--build", args.output / "first/native",
          "--parent-source", parent, "--parent-build", parent_output / "native",
          "--install-report", args.install_report, "--output", args.output / "qualification"], oracle=True)
    result = json.loads((args.output / "qualification/report.json").read_bytes())
    assert result["status"] == "PASS"
    assert len(result["oracle_checks"]) == 11 and all(value is True for value in result["oracle_checks"].values())
    assert result["source_sha256"] == first["source_sha256"] and result["native_sha256"] == first["native_sha256"]
    parent_build = json.loads((parent_output / "native/build.json").read_bytes())
    assert result["parent_native_sha256"] == parent_build["native_sha256"]
    stage("seed-layouts", [args.oracle_python, "-I", "-B", HERE / "seed_layouts.py",
          "--repository", REPOSITORY, "--build", args.output / "first/native",
          "--parent-source", parent, "--install-report", args.install_report,
          "--output", args.output / "seed-layouts"], oracle=True)
    seed_path = args.output / "seed-layouts/qualification.json"
    seeded = json.loads(seed_path.read_bytes())
    assert seeded["status"] == "SCOPED_PASS"
    assert len(seeded["oracle_checks"]) == 11 and all(value is True for value in seeded["oracle_checks"].values())
    assert seeded["source_sha256"] == first["source_sha256"] and seeded["native_sha256"] == first["native_sha256"]
    assert seeded["cases"] == len(seeded["rows"]) > 0
    assert seeded["seeded_backward_rounds"] == sum(len(row["rounds"]) for row in seeded["rows"])
    for name, build in (("first", first), ("second", second), ("parent", parent_build)):
        directory = args.output / name / "native"
        assert json.loads((directory / "build.json").read_bytes()) == build
        assert sha(directory / "runtime.hepta") == build["source_sha256"]
        assert sha(directory / "heptatorch") == build["native_sha256"]
        assert all(sha(directory / (unit["name"] + ".o")) == unit["object_sha256"] for unit in build["units"])
    for path, expected in inputs.items():
        if sha(Path(path)) != expected:
            raise ValueError("executed square source changed: " + path)
    report = {"schema": "heptatorch.strided-square-ci.v1", "status": "PASS",
              "source_sha256": first["source_sha256"], "native_sha256": first["native_sha256"],
              "cases": result["cases"], "view_backward_cases": result["view_backward_cases"],
              "seed_layout_cases": seeded["cases"], "seeded_backward_rounds": seeded["seeded_backward_rounds"],
              "functions": first["functions"], "units": len(first["units"]),
              "two_cold_builds_identical": True, "source_inputs": inputs,
              "parent_refusals": result["parent_refusals"],
              "parent_successes_preserved": result["parent_successes_preserved"],
              "qualification_sha256": sha(args.output / "qualification/report.json"),
              "seed_layout_qualification_sha256": sha(seed_path),
              "qualifications": {"geometry": {"report_sha256": sha(args.output / "qualification/report.json"), "report": result},
                                 "seed-layouts": {"report_sha256": sha(seed_path), "report": seeded}},
              "processes": stages, "canonical_credit": False, "full_pytorch_rewrite_complete": False}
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
    reserve = args.output / ".failure-space-reserve"
    try:
        with reserve.open("xb") as stream:
            stream.write(bytes(1024 * 1024))
            stream.flush()
            os.fsync(stream.fileno())
        result = run(args)
        print(json.dumps({key: result[key] for key in ("status", "cases", "view_backward_cases", "native_sha256")}, sort_keys=True))
    except BaseException:
        reserve.unlink(missing_ok=True)
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(), "runtime_qualified": False})
        raise
    finally:
        reserve.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
