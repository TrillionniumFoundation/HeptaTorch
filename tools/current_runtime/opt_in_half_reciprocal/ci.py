#!/usr/bin/env python3
"""Cold-build native Half reciprocal twice and execute its full independent matrix."""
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
    pinned = ((parent, PARENT), (parent_image, PARENT_IMAGE), (compiler, COMPILER), (linker, LINKER))
    for path, expected in pinned:
        if sha(path) != expected:
            raise ValueError("fixed Half reciprocal input differs: " + str(path))
    inputs = {str(path): sha(path) for path in HERE.iterdir() if path.is_file()}
    inputs.update({str(path): digest for path, digest in pinned})
    stages = []
    env = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    core = [sys.executable, "-I", "-S", "-B"]

    def stage(name, argv):
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        stdout, stderr = [a.output / (name + suffix) for suffix in (".stdout", ".stderr")]
        start = time.monotonic()
        command = [str(x) for x in argv]
        with stdout.open("xb") as out, stderr.open("xb") as err:
            process = subprocess.run(command, env=env, cwd=REPOSITORY, stdout=out, stderr=err)
        row = {"name": name, "argv": command, "exit_code": process.returncode,
               "seconds": time.monotonic() - start, "stdout_EOF": True, "stderr_EOF": True,
               "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)}
        stages.append(row)
        save(a.output / "processes.json", stages)
        if process.returncode:
            raise RuntimeError("Half reciprocal stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    stage("source-controls", [*core, HERE / "source_controls.py", "--parent-source", parent,
                              "--output", a.output / "source-controls.json"])
    stage("oracle-profile", [a.oracle_python, "-I", "-B", HERE / "oracle_profile.py",
                             "--output", a.output / "oracle-profile"])
    for label in ("first", "second"):
        output = a.output / label
        argv = [*core, HERE / "project.py", "--parent-source", parent, "--output", output]
        if label == "second":
            argv += ["--expected-build", a.output / "first/native/build.json"]
        stage(label + "-project", argv)
        stage(label + "-build", [*core, HERE.parent / "build.py", "--manifest", output / "source/manifest.json",
                                "--source-root", output / "source", "--compiler", compiler,
                                "--linker", linker, "--output", output / "native"])
    stage("qualify", [a.oracle_python, "-I", "-B", HERE / "qualify.py", "--parent", parent_image,
                      "--parent-source", parent, "--build", a.output / "first/native",
                      "--second-build", a.output / "second/native", "--install-report", a.install_report,
                      "--output", a.output / "qualification"])
    result = json.loads((a.output / "qualification/result.json").read_bytes())
    if (result["status"] != "SCOPED_PASS" or not all(result["oracle_checks"].values()) or
            result["complete_bit_patterns_per_dtype"] != 65536 or
            result["complete_scalar_tail_bit_patterns_per_dtype"] != 65536 or
            result["case_count"] != 4604 or result["owner_case_count"] != 374 or
            result["scalar_tail_case_count"] != 4230 or result["elements"] != 806422 or
            len(result["resource_controls"]) != 2 or len(result["retained_regressions"]) != 10):
        raise ValueError("incomplete Half reciprocal matrix")
    for path, expected in inputs.items():
        if sha(Path(path)) != expected:
            raise ValueError("executed Half reciprocal input changed: " + path)
    report = {"schema": "heptatorch.half-reciprocal-ci.v1", "status": "PASS",
              "source_sha256": result["source_sha256"], "native_sha256": result["native_sha256"],
              "case_count": result["case_count"], "elements": result["elements"],
              "owner_case_count": result["owner_case_count"],
              "scalar_tail_case_count": result["scalar_tail_case_count"],
              "complete_bit_patterns_per_dtype": result["complete_bit_patterns_per_dtype"],
              "complete_scalar_tail_bit_patterns_per_dtype": result["complete_scalar_tail_bit_patterns_per_dtype"],
              "exact_rational_reciprocal_elements": result["exact_rational_reciprocal_elements"],
              "two_cold_builds_identical": True, "source_inputs": inputs,
              "qualification_sha256": sha(a.output / "qualification/result.json"), "processes": stages,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(a.output / "ci.json", report)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        p.add_argument("--" + name, type=lambda x: Path(x).absolute(), required=True)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        result = run(a)
        print(json.dumps({key: result[key] for key in ("status", "case_count", "elements", "native_sha256")}))
    except BaseException:
        save(a.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(),
                                        "runtime_qualified": False})
        raise


if __name__ == "__main__":
    main()
