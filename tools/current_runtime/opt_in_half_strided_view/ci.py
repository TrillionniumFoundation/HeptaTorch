#!/usr/bin/env python3
"""Cold-build Half strided views twice and execute every alias and resource fixture."""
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
    temporary = path.with_name(path.name + ".pending")
    with temporary.open("w") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def run(args):
    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    compiler = args.prepared_runtime / "inputs/stack-module-compiler"
    linker = args.prepared_runtime / "inputs/generator-session-linker"
    for path, digest in ((parent, PARENT), (compiler, COMPILER), (linker, LINKER)):
        if sha(path) != digest:
            raise ValueError("fixed native build input differs: " + str(path))
    watched = {path: sha(path) for path in HERE.iterdir()
               if path.is_file() and path.suffix in (".py", ".hepta", ".json")}
    processes = []
    environment = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
                   "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}

    def stage(name, command):
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        stdout, stderr = (args.output / (name + suffix) for suffix in (".stdout", ".stderr"))
        started = time.monotonic()
        with stdout.open("xb") as out, stderr.open("xb") as err:
            result = subprocess.run([str(value) for value in command], cwd=REPOSITORY,
                                    env=environment, stdout=out, stderr=err)
        processes.append({"stage": name, "argv": [str(value) for value in command],
                          "exit_code": result.returncode, "seconds": time.monotonic() - started,
                          "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr),
                          "stdout_EOF": True, "stderr_EOF": True})
        save(args.output / "processes.json", processes)
        if result.returncode:
            raise RuntimeError(name + " failed:\n" + stderr.read_text()[-8000:])

    builds = {}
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
        builds[name] = json.loads((output / "native/build.json").read_bytes())
    first, second = builds["first"], builds["second"]
    assert first["source_sha256"] == second["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"]
    assert [(u["name"], u["object_sha256"]) for u in first["units"]] == [
        (u["name"], u["object_sha256"]) for u in second["units"]]
    stage("qualify", [args.oracle_python, "-I", "-B", HERE / "qualify.py",
          "--repository", REPOSITORY, "--build", args.output / "first/native",
          "--parent-source", parent, "--parent-build", args.prepared_runtime / "candidate/native",
          "--install-report", args.install_report, "--output", args.output / "qualification"])
    report_path = args.output / "qualification/report.json"
    report = json.loads(report_path.read_bytes())
    assert report["status"] == "SCOPED_PASS" and report["cases"] == report["required_cases"]
    assert report["cases"] == 1843 and report["newly_accepted_half_cases"] == 1600
    assert report["exhaustive_cases"] == 4 and report["view_backward_cases"] == 81
    assert len(report["controls"]) == 34 and len(report["resource_controls"]) == 2
    assert all(r["identical_request_recovered"] and r["owner_unchanged_at_failure"] for r in report["resource_controls"])
    assert len(report["oracle_checks"]) == 11 and all(v is True for v in report["oracle_checks"].values())
    assert report["source_sha256"] == first["source_sha256"] and report["native_sha256"] == first["native_sha256"]
    for name, build in builds.items():
        directory = args.output / name / "native"
        assert sha(directory / "runtime.hepta") == build["source_sha256"]
        assert sha(directory / "heptatorch") == build["native_sha256"]
        assert all(sha(directory / (u["name"] + ".o")) == u["object_sha256"] for u in build["units"])
    assert all(sha(path) == digest for path, digest in watched.items())
    result = {"schema": "heptatorch.half-strided-view-ci.v1", "status": "SCOPED_PASS",
              "source_sha256": first["source_sha256"], "native_sha256": first["native_sha256"],
              "functions": first["functions"], "two_cold_builds_identical": True,
              "qualification": report, "qualification_sha256": sha(report_path),
              "source_inputs": {str(p): digest for p, digest in watched.items()},
              "processes": processes, "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "ci.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        report = run(args)
        print(json.dumps({key: report[key] for key in ("status", "functions", "native_sha256")}))
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
