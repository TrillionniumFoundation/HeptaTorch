#!/usr/bin/env python3
"""Collect full frozen layout populations with the existing private fixed Torch.

Invoked as Python -I -S -B -c SOURCE SOURCE WORKSPACE, with a pinned source
manifest on stdin. It creates one isolated source/output tree and never edits
the private reference installation or an existing project checkout.
"""
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import traceback


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular input")
    state = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block); size += len(block)
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(after) and size == before.st_size, "stable complete input")
    return dict(bytes=size, sha256=state.hexdigest(), mode=stat.S_IMODE(before.st_mode))


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated source staging and supervision")
    driver, work = sys.argv[1], Path(sys.argv[2])
    manifest_raw = sys.stdin.buffer.read()
    manifest = json.loads(manifest_raw)
    need(sha(driver.encode()) == manifest["driver_sha256"], "externally pinned complete driver")
    need(work.is_absolute() and not work.exists(), "new exclusive collection workspace")
    work.mkdir(parents=True, exist_ok=False)
    (work / "driver.py").write_text(driver)
    (work / "source-manifest.json").write_bytes(manifest_raw)
    source, output = work / "source", work / "observations"
    output.mkdir()
    prefix = Path("/data/heptatorch-1b03-original35/private-v2")
    python = prefix / "bin/python3.12"
    copied = Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
    report = dict(schema="heptatorch.layout.actual-private-torch-driver.v1", status="RUNNING",
        source_commit=manifest["commit"], source_files=manifest["files"], executions={},
        native_executed=False, fresh_Torch_execution=False, full_pytorch_rewrite_complete=False,
        private_installation_mutated=False, failures=[])
    private_before = reference_before = supervisor = None

    def git(label, args):
        completed = subprocess.run(["/usr/bin/git", *args], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=900)
        (work / (label + ".stdout")).write_bytes(completed.stdout)
        (work / (label + ".stderr")).write_bytes(completed.stderr)
        row = dict(argv=["/usr/bin/git", *args], exit_code=completed.returncode,
            stdout=dict(bytes=len(completed.stdout), sha256=sha(completed.stdout)),
            stderr=dict(bytes=len(completed.stderr), sha256=sha(completed.stderr)))
        report["executions"][label] = row
        need(completed.returncode == 0, "source staging failed: " + label)
        return completed.stdout

    def source_check():
        observed = {name: identity(source / name) for name in manifest["files"]}
        for name, row in observed.items():
            need(all(row[key] == manifest["files"][name][key] for key in ("bytes", "sha256")),
                 "entire fixed source differs: " + name)
        return observed

    def census():
        rows, inodes = {}, set()
        for path in sorted(prefix.rglob("*")):
            state = path.lstat()
            if stat.S_ISDIR(state.st_mode):
                continue
            key = state.st_dev, state.st_ino
            need(key not in inodes, "unique independent private files")
            inodes.add(key)
            rows[str(path.relative_to(prefix))] = identity(path)
        need(len(rows) == 17482, "complete existing private reference population")
        return rows

    def phase(label, command, budget=1800):
        directory = output / (label + "-execution")
        directory.mkdir()
        try:
            with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
                result = supervisor.execute(command, directory, budget, cwd=source, mirror_stderr=False)
        finally:
            receipt = directory / "runner.json"
            if receipt.is_file():
                report["executions"][label] = json.loads(receipt.read_bytes())
        need(result == report["executions"][label] and result["started"]
             and result["exit_code"] == 0 and result["stdout_EOF"] and result["stderr_EOF"]
             and not result.get("timed_out") and not result["forced_cleanup"]
             and not result["cleanup_errors"] and result["stderr_bytes"] == 0,
             "complete successful supervised reference phase: " + label)
        for channel in ("stdout", "stderr"):
            actual = identity(directory / ("runner." + channel))
            need(actual["bytes"] == result[channel + "_bytes"]
                 and actual["sha256"] == result[channel + "_sha256"], "whole supervised stream")

    def custody(label):
        phase(label, [str(python), "-I", "-B", str(source / "tests/common2019_base270_v1/reference.py"),
            "--prefix", str(prefix), "--manifest", str(copied), "--output", str(output / (label + ".json"))])
        value = json.loads((output / (label + ".json")).read_bytes())
        need(value["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
             and value["wheel_members"] == 12567 and value["installation_files"] == 17482,
             "entire original private installation admitted")
        return value

    try:
        git("clone", ["clone", "--no-checkout", "--filter=blob:none", "--depth=1", "--single-branch",
            "https://github.com/TrillionniumFoundation/HeptaTorch.git", str(source)])
        git("fetch", ["-C", str(source), "fetch", "--no-tags", "--depth=1", "origin", manifest["commit"]])
        git("checkout", ["-C", str(source), "checkout", manifest["commit"], "--", *manifest["files"]])
        report["source_before"] = source_check()
        supervisor_path = source / "tests/current_runtime_process.py"
        spec = importlib.util.spec_from_file_location("fixed_layout_reference_supervisor", supervisor_path)
        supervisor = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(supervisor)
        report["private_manifest_before"] = identity(copied)
        need(report["private_manifest_before"]["sha256"] ==
             "95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3",
             "fixed existing private reference manifest")
        reference_before = custody("reference-before")
        report["reference_before"] = reference_before
        private_before = census()
        dump(output / "private-inventory-before.json", private_before)
        report["gates"] = {}
        for name, script, count, expected in (
            ("expand", "tests/rankn_expand_v1/reference.py", 2676, "PASS_ACTUAL_PINNED_TORCH_EXPAND_REFERENCE"),
            ("repeat", "tests/rankn_repeat_v1/reference.py", 2004, "PASS_ACTUAL_TORCH_FINITE_REFERENCE"),
            ("unfold", "tests/rankn_unfold_v1/reference.py", 1800, "PASS_ACTUAL_TORCH_UNFOLD_REFERENCE")):
            command = [str(python), "-I", "-B", str(source / script), "--output", str(output / name)]
            if name != "repeat":
                command += ["--wheel", str(prefix / "pytorch-reference-wheel.whl")]
            phase(name, command, 7200)
            result = json.loads((output / name / "report.json").read_bytes())
            need(result["status"] == expected and result["torch_executed"] is True
                 and result.get("count", result.get("cases")) == count,
                 "complete actual frozen reference population: " + name)
            report["fresh_Torch_execution"] = True
            report["gates"][name] = dict(status=result["status"], cases=count,
                report=identity(output / name / "report.json"), population_sha256=result["population_sha256"])
            print(json.dumps(dict(phase=name, status=result["status"], cases=count)), flush=True)
        report["status"] = "PASS_ACTUAL_PRIVATE_TORCH_LAYOUT6480"
    except BaseException as error:
        report["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        if reference_before is not None:
            try:
                report["reference_after"] = custody("reference-after")
                need(report["reference_after"] == reference_before, "complete private custody unchanged")
                private_after = census()
                dump(output / "private-inventory-after.json", private_after)
                need(private_after == private_before, "all 17482 private file bytes and modes unchanged")
                need(identity(copied) == report["private_manifest_before"], "private manifest unchanged")
                report["private_inventory_before"] = identity(output / "private-inventory-before.json")
                report["private_inventory_after"] = identity(output / "private-inventory-after.json")
            except BaseException as error:
                report["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if "source_before" in report:
            try:
                report["source_after"] = source_check()
                need(report["source_after"] == report["source_before"], "all source files unchanged")
            except BaseException as error:
                report["failures"].append(dict(type=type(error).__name__, message=str(error)))
        if report["failures"]:
            report["status"] = "FAIL"
        dump(work / "report.json", report)
        print(json.dumps(dict(status=report["status"], failures=report["failures"])), flush=True)
    return 0 if report["status"] == "PASS_ACTUAL_PRIVATE_TORCH_LAYOUT6480" else 1


if __name__ == "__main__":
    raise SystemExit(main())
