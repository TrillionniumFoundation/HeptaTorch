#!/usr/bin/env python3
"""Admit two existing cold builds and freshly execute all reciprocal observers."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def admit(a, ci):
    parent = a.prepared_runtime / "candidate/aggregate.hepta"
    for path, expected in ((parent, ci.PARENT),
                           (a.prepared_runtime / "inputs/stack-module-compiler", ci.COMPILER),
                           (a.prepared_runtime / "inputs/generator-session-linker", ci.LINKER)):
        assert sha(path) == expected, ("prepared input differs", str(path))
    original = load(HERE.parent / "opt_in_round_autograd/qualify.py", "existing_reciprocal_dependencies")
    common_path = HERE.parent / "unified_cpu/qualify.py"
    assert sha(common_path) == original.PINS["unified_cpu/qualify.py"]
    common = load(common_path, "existing_reciprocal_build_admission")
    project = load(HERE / "project.py", "existing_reciprocal_source")
    builds = {}
    pins = {str(path): sha(path) for directory in (HERE, HERE.parent / "native_gradient_layout")
            for path in directory.iterdir() if path.is_file()}
    admissions = []
    for name in ("first", "second"):
        prior = a.cold_builds / name
        built, bound = common.admit_build(REPOSITORY, prior / "native")
        assert built["status"] == "PASS_NATIVE_BUILD_ONLY" and not built["objects_reused"]
        source = project.verify(parent.read_bytes(), (prior / "native/runtime.hepta").read_bytes())
        bindings = {str(path): hashlib.sha256(raw).hexdigest() for path, raw in bound.items()}
        del bound
        shutil.copytree(prior, a.output / name, copy_function=os.link)
        copied, copied_bound = common.admit_build(REPOSITORY, a.output / name / "native")
        assert copied == built
        for path, raw in copied_bound.items():
            pins[str(path)] = hashlib.sha256(raw).hexdigest()
        del copied_bound
        admissions.append({"name": name, "original_build_directory": str(prior / "native"),
                           "original_build_report_sha256": sha(prior / "native/build.json"),
                           "source": source, "original_bound_inputs": bindings})
        builds[name] = built
    first, second = builds["first"], builds["second"]
    assert first["source_sha256"] == second["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"]
    assert [(unit["name"], unit["object_sha256"]) for unit in first["units"]] == [
        (unit["name"], unit["object_sha256"]) for unit in second["units"]]
    ci.save(a.output / "cold-build-admission.json", {
        "status": "PASS_EXISTING_COLD_BUILD_ADMISSION", "admissions": admissions,
        "two_original_cold_builds_identical": True, "new_native_build_execution": False,
        "builds": builds, "input_pins": pins})
    return builds


def process_memory(pid):
    try:
        return {line.split(":")[0]: line.split(":", 1)[1].strip()
                for line in Path(f"/proc/{pid}/status").read_text().splitlines()
                if line.startswith(("VmRSS:", "VmHWM:", "VmSize:", "RssAnon:", "RssFile:"))}
    except FileNotFoundError:
        return {}


def stage(a, ci, name, command, stages, environment):
    print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
    stdout, stderr = (a.output / (name + suffix) for suffix in (".stdout", ".stderr"))
    start, peak_rss = time.monotonic(), 0
    driver_memory = process_memory(os.getpid())
    with stdout.open("xb") as out, stderr.open("xb") as err, (a.output / (name + ".memory.jsonl")).open("x") as memory:
        process = subprocess.Popen([str(value) for value in command], cwd=REPOSITORY,
                                   env=environment, stdout=out, stderr=err)
        try:
            while process.poll() is None:
                values = process_memory(process.pid)
                peak_rss = max(peak_rss, int(values.get("VmRSS", "0").split()[0]))
                memory.write(json.dumps({"seconds": time.monotonic() - start, "pid": process.pid,
                                         "observer_process": values}) + "\n")
                memory.flush()
                time.sleep(.25)
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=5)
    stages.append({"stage": name, "argv": [str(value) for value in command],
                   "exit_code": process.returncode, "seconds": time.monotonic() - start,
                   "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr),
                   "stdout_EOF": True, "stderr_EOF": True,
                   "driver_memory_before_launch": driver_memory,
                   "observed_child_peak_rss_kb": peak_rss,
                   "child_memory_is_complete_process_tree": False})
    ci.save(a.output / "processes.json", stages)
    if process.returncode:
        raise RuntimeError("existing reciprocal qualification failed: " + name + "\n" + stderr.read_text()[-8000:])


def run(a, ci):
    stages, reports = [], {}
    environment = {**os.environ, "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
                   "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    # The source/object parser exits before Torch starts, so its Python arenas
    # do not remain resident alongside the independent numerical observer.
    admission_command = [sys.executable, "-I", "-S", "-B", Path(__file__), "--admit-only"]
    for name in ("prepared-runtime", "cold-builds", "oracle-python", "install-report", "output"):
        admission_command += ["--" + name, getattr(a, name.replace("-", "_"))]
    stage(a, ci, "cold-build-admission", admission_command, stages, environment)
    admitted = json.loads((a.output / "cold-build-admission.json").read_bytes())
    first = admitted["builds"]["first"]
    pins = admitted["input_pins"]
    parent = a.prepared_runtime / "candidate/aggregate.hepta"
    for name, script, filename in (("autograd", "qualify.py", "qualification.json"),
                                   ("strided", "strided.py", "report.json"),
                                   ("seed-layouts", "seed_layouts.py", "qualification.json")):
        command = [a.oracle_python, "-I", "-B", HERE / script, "--repository", REPOSITORY,
                   "--build", a.output / "first/native", "--parent-source", parent,
                   "--install-report", a.install_report, "--output", a.output / name]
        if name in ("autograd", "strided"):
            command += ["--parent-build", a.prepared_runtime / "candidate/native"]
        stage(a, ci, name, command, stages, environment)
        report_path = a.output / name / filename
        report = json.loads(report_path.read_bytes())
        assert report["status"] in ("PASS", "SCOPED_PASS") and all(report["oracle_checks"].values())
        assert report["source_sha256"] == first["source_sha256"] and report["native_sha256"] == first["native_sha256"]
        reports[name] = {"report_sha256": sha(report_path), "report": report}
    assert all(sha(Path(path)) == expected for path, expected in pins.items())
    result = {"schema": "heptatorch.reciprocal-f32-autograd-ci.v1", "status": "SCOPED_PASS",
              "source_sha256": first["source_sha256"], "native_sha256": first["native_sha256"],
              "functions": first["functions"], "two_cold_builds_identical": True,
              "cold_builds_origin": str(a.cold_builds), "new_native_build_execution": False,
              "fresh_qualification_execution": True, "cold_build_admission_sha256": sha(a.output / "cold-build-admission.json"),
              "source_inputs": {path: expected for path, expected in pins.items()
                                if str(HERE.parent) in path},
              "bound_native_inputs": {path: expected for path, expected in pins.items()
                                      if str(HERE.parent) not in path},
              "qualifications": reports, "processes": stages,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    ci.save(a.output / "ci.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "cold-builds", "oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--admit-only", action="store_true", help=argparse.SUPPRESS)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    ci = load(HERE / "ci.py", "existing_reciprocal_ci_helpers")
    if a.admit_only:
        admit(a, ci)
        return
    a.output.mkdir(parents=True, exist_ok=False)
    reserve = a.output / ".termination-reserve"
    try:
        with reserve.open("xb") as stream:
            stream.write(bytes(1 << 20))
            stream.flush()
            os.fsync(stream.fileno())
        (a.output / "executed-qualify-existing.py").write_bytes(Path(__file__).read_bytes())
        report = run(a, ci)
        reserve.unlink()
        print(json.dumps({key: report[key] for key in ("status", "functions", "native_sha256")}, sort_keys=True))
    except BaseException:
        reserve.unlink(missing_ok=True)
        ci.save(a.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(), "runtime_qualified": False})
        raise


if __name__ == "__main__":
    main()
