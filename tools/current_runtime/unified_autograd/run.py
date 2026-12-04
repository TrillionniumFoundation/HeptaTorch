#!/usr/bin/env python3
"""Run the complete common CPU suite inventory against one cold native image."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SUITES = ("round-ad", "round-layout", "round-cross", "rounding-ad", "rounding-retained",
          "abs-ad", "floating-arg", "floating-resources", "arg", "scan", "count", "logical",
          "product", "extrema", "common", "mixed", "arg-resources", "scan-resources", "f64-strided")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "second-build", "parent-build", "parent-source",
                 "base-build", "round-parent-build", "pre-f64-build", "torch-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--profile", choices=("expanded", "fixed"), default="fixed")
    parser.add_argument("--jobs", type=int, choices=(1, 2), default=2)
    parser.add_argument("--suite", choices=SUITES, action="append")
    parser.add_argument("--retain-uncompressed", action="store_true")
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    if a.output == a.repository or a.repository in a.output.parents:
        raise ValueError("execution output must be outside the source checkout")
    a.output.mkdir(parents=True, exist_ok=False)
    for name in ("archives", "logs", "reports"):
        (a.output / name).mkdir()
    source_path = HERE / ("fixed.py" if a.profile == "fixed" else "expanded.py")
    project = load(source_path, "common_run_project")
    admission = project.source_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes())
    first = json.loads((a.build / "build.json").read_text())
    second = json.loads((a.second_build / "build.json").read_text())
    assert first["status"] == second["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert first["source_sha256"] == second["source_sha256"] == admission["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"]
    assert [(u["name"], u["object_sha256"]) for u in first["units"]] == [(u["name"], u["object_sha256"]) for u in second["units"]]
    assert sha(a.build / "heptatorch") == sha(a.second_build / "heptatorch") == first["native_sha256"]
    f64 = load(HERE.parent / "opt_in_f64_unary_strided/project.py", "common_f64_project")
    f64_admission = f64.source_report((a.pre_f64_build / "runtime.hepta").read_bytes(),
                                      (a.build / "runtime.hepta").read_bytes(), composed=True)
    archiver = load(HERE.parent / "unified_round_arg/run.py", "common_run_archiver")
    watched = {str(path): sha(path) for path in
               (Path(__file__), HERE / "qualify.py", HERE / "common_controls.py", source_path,
                HERE.parent / "unified_round_arg/run.py", HERE.parent / "opt_in_f64_unary_strided/qualify.py",
                a.parent_source, a.install_report)}
    selected = tuple(a.suite or SUITES)
    if len(set(selected)) != len(selected):
        raise ValueError("duplicate suites")
    report = {"schema": "heptatorch.unified-autograd-run.v1", "status": "RUNNING",
              "profile": a.profile, "source_sha256": first["source_sha256"],
              "native_sha256": first["native_sha256"], "functions": first["functions"], "units": len(first["units"]),
              "two_cold_builds_objects_and_elf_identical": True,
              "complete_suite_inventory": list(SUITES), "selected_suites": list(selected),
              "all_required_suites_selected": selected == SUITES, "source_admission": admission,
              "f64_parent_admission": f64_admission, "source_pins": watched, "suites": [],
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")

    def execute(suite):
        destination = a.output / suite
        if suite == "f64-strided":
            command = [str(a.torch_python), "-I", "-B", str(HERE.parent / "opt_in_f64_unary_strided/qualify.py"),
                       "--repository", str(a.repository), "--build", str(a.second_build),
                       "--parent-build", str(a.pre_f64_build),
                       "--parent-source", str(a.pre_f64_build / "runtime.hepta"), "--composed-parent",
                       "--install-report", str(a.install_report), "--output", str(destination)]
        else:
            command = [str(a.torch_python), "-I", "-B", str(HERE / "qualify.py"), "--profile", a.profile,
                       "--suite", suite, "--repository", str(a.repository), "--build", str(a.second_build),
                       "--parent-build", str(a.parent_build), "--parent-source", str(a.parent_source),
                       "--base-build", str(a.base_build), "--round-parent-build", str(a.round_parent_build),
                       "--install-report", str(a.install_report), "--output", str(destination)]
        started = time.monotonic()
        stdout_path, stderr_path = (a.output / "logs" / (suite + "." + suffix) for suffix in ("stdout", "stderr"))
        timed_out = False
        with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
            process = subprocess.Popen(command, cwd=a.repository, env=environment, stdout=stdout,
                                       stderr=stderr, start_new_session=True)
            try:
                process.wait(timeout=1800)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
        record = {"suite": suite, "argv": command, "exit_code": process.returncode,
                  "timed_out": timed_out, "elapsed_seconds": time.monotonic() - started,
                  "stdout_EOF": True, "stderr_EOF": True,
                  "stdout_sha256": sha(stdout_path), "stderr_sha256": sha(stderr_path)}
        if process.returncode != 0 or timed_out:
            diagnostic = stderr_path.read_bytes()
            print(json.dumps({"status": "FAILED_SUITE_PROCESS", "suite": suite,
                "exit_code": process.returncode, "timed_out": timed_out,
                "stderr_bytes": len(diagnostic), "stderr_sha256": sha(stderr_path),
                "stderr_tail": diagnostic[-16384:].decode("utf-8", "replace"),
                "stderr_tail_truncated": len(diagnostic) > 16384,
                "complete_stderr_retained": str(stderr_path)}, sort_keys=True),
                file=sys.stderr, flush=True)
        receipt = destination / "qualification.json"
        if receipt.is_file():
            result = json.loads(receipt.read_text())
            record.update({key: result.get(key) for key in
                           ("status", "native_sha256", "source_sha256", "cases", "frames",
                            "actual_resource_controls", "seeded_backward_rounds", "no_grad_cases",
                            "strided_cases", "canonical_regression_cases")})
            record["qualification_sha256"] = sha(receipt)
            record["all_oracle_checks_pass"] = bool(result.get("oracle_checks")) and all(result["oracle_checks"].values())
            compact = {key: value for key, value in result.items() if key not in
                       ("source_admission", "source", "rows", "controls", "resource_results", "graph_compositions")}
            save(a.output / "reports" / (suite + ".json"), compact)
        else:
            record["status"] = "INCOMPLETE"
        if destination.is_dir():
            archive = archiver.archive(destination, a.output / "archives" / (suite + ".tar.xz"))
            save(a.output / "archives" / (suite + ".members.json"), archive)
            record["archive"] = {key: value for key, value in archive.items() if key != "members"}
            if not a.retain_uncompressed:
                shutil.rmtree(destination)
        return record

    save(a.output / "run.json", report)
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        pending = {pool.submit(execute, suite): suite for suite in selected}
        for future in as_completed(pending):
            try:
                item = future.result()
            except BaseException as error:
                item = {"suite": pending[future], "status": "RUNNER_FAILURE", "error": repr(error)}
            report["suites"].append(item)
            save(a.output / "run.json", report)
            print(json.dumps({key: value for key, value in item.items() if key not in ("argv", "archive")}, sort_keys=True), flush=True)
    report["inputs_unchanged"] = all(sha(path) == digest for path, digest in watched.items())
    report["source_still_matches"] = project.source_report(
        a.parent_source.read_bytes(), (a.second_build / "runtime.hepta").read_bytes()) == admission
    passed = len(report["suites"]) == len(selected) and all(
        item.get("exit_code") == 0 and not item.get("timed_out") and item.get("status") == "SCOPED_PASS"
        and item.get("native_sha256") == first["native_sha256"] and item.get("all_oracle_checks_pass")
        for item in report["suites"])
    report["status"] = "SCOPED_PASS" if passed and report["inputs_unchanged"] and report["source_still_matches"] else "FAIL"
    report["primary_matrix_rows"] = sum(item.get("cases") or 0 for item in report["suites"])
    report["separate_f64_rows"] = sum((item.get("strided_cases") or 0) + (item.get("canonical_regression_cases") or 0)
                                     for item in report["suites"])
    report["actual_resource_controls"] = sum(item.get("actual_resource_controls") or 0 for item in report["suites"])
    save(a.output / "run.json", report)
    print(json.dumps({key: report[key] for key in
                     ("status", "native_sha256", "primary_matrix_rows", "separate_f64_rows",
                      "actual_resource_controls", "all_required_suites_selected")}, sort_keys=True))
    return 0 if report["status"] == "SCOPED_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
