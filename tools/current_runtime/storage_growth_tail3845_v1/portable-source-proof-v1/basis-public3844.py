#!/usr/bin/env python3
"""Build the complete3844 HIA runtime through all three fresh admitted stages."""
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import stat
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = dict(bytes=12608599, sha256="7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb")
NATIVE = dict(bytes=13398016, sha256="918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f")
SUPERVISOR = dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
STAGES = {
    "parent3838": dict(
        source=dict(bytes=12576479, sha256="59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec"),
        native=dict(bytes=13365248, sha256="616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff"),
        calls=31568, timeout=14400),
    "saved3840": dict(
        source=dict(bytes=12592828, sha256="215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1"),
        native=dict(bytes=13381632, sha256="8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac"),
        calls=31609, timeout=8400),
    "current3844": dict(source=SOURCE, native=NATIVE, calls=30931, timeout=7200),
}
LIMITS = dict(blocks=2560, blocks_per_function=256, functions=256,
              image_bytes=16777216, instructions=8192, link_bytes=33554432,
              object_bytes=1048576, objects=64, parameters=16, results=3,
              source_bytes=1048576, stack_bytes=8388608,
              stack_path_bytes=8384512, stack_reserve_bytes=4096)
BAD = ("timed_out", "execution_error", "forced_cleanup", "cleanup_errors",
       "terminated_process_groups", "running_descendants_after_cleanup")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
            s.st_mtime_ns, s.st_ctime_ns]


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def relative(name):
    p = Path(name)
    need(not p.is_absolute() and p.parts and ".." not in p.parts and "\\" not in name,
         "closed repository-relative path")
    return p


def save(path, value):
    raw = value if isinstance(value, bytes) else encoded(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    need(path.read_bytes() == raw, "complete new output readback")


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and
         sys.flags.dont_write_bytecode, "run with python3 -I -S -B")
    need(sys.version_info >= (3, 11) and sys.platform == "linux" and
         platform.machine() == "x86_64", "Linux x86-64 and Python3.11 or newer")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, default=HERE.parents[3])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo = args.repository.resolve(strict=True)
    out = args.output.absolute()
    need(not out.exists() and not out.is_symlink(), "choose a new output directory")
    inputs = {}

    def read(path, want=None, mode=0o644):
        path = Path(path)
        s = path.lstat()
        need(stat.S_ISREG(s.st_mode) and not path.is_symlink() and
             s.st_nlink == 1 and stat.S_IMODE(s.st_mode) == mode,
             "ordinary exact-mode input " + str(path))
        raw = path.read_bytes()
        need(physical(s) == physical(path.lstat()) and len(raw) == s.st_size,
             "complete stable input " + str(path))
        if want is not None:
            need(pin(raw) == {k: want[k] for k in ("bytes", "sha256")},
                 "whole frozen input " + str(path))
        row = dict(**pin(raw), mode=mode, physical=physical(s))
        key = str(path.resolve())
        need(key not in inputs or inputs[key] == row, "same entire physical input")
        inputs[key] = row
        return raw

    lock = json.loads(read(HERE / "source-lock.json"))
    need(len(lock["files"]) == 3 and
         {r["path"] for r in lock["files"]} == {"build.py", "candidate.json", "README.md"} and
         not any(p.is_symlink() for p in HERE.rglob("*")) and
         {p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()} ==
         {"build.py", "candidate.json", "README.md", "source-lock.json"},
         "complete closed four-file public entry")
    for row in lock["files"]:
        read(HERE / relative(row["path"]), row)
    config_raw = read(HERE / "candidate.json")
    config = json.loads(config_raw)
    need(config["schema"] == "heptatorch.public3844.complete-build-inputs.v1" and
         config["source"] == SOURCE and config["native"] == NATIVE,
         "complete3844 source and native contract")
    need(config["stage_budgets"] == {k: v["timeout"] for k, v in STAGES.items()} and
         config["original_inner_phase_timeout_seconds"] == 1200 and
         config["original_native_producer_timeout_seconds"] == 3600 and
         config["original_limits"] == LIMITS, "all original process budgets and14 limits")
    source_rows = config["repository_inputs"]
    need(len(source_rows) == len({r["path"] for r in source_rows}) == 539,
         "all539 distinct complete repository inputs")
    for row in source_rows:
        path = repo / relative(row["path"])
        need(row["mode"] == 0o644, "unchanged source input mode")
        raw = read(path, row, row["mode"])
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest()
             == row["git_blob"], "whole committed Git input")
    need(set(config["entry_paths"]) == set(STAGES) | {"supervisor"},
         "exact three original stage entries and supervisor")
    entries = {k: repo / relative(v) for k, v in config["entry_paths"].items()}
    need(all(str(p.resolve()) in inputs for p in entries.values()),
         "every executable Python input is already whole-file bound")
    read(entries["supervisor"], SUPERVISOR)
    process = module(entries["supervisor"], "public3844_original_process")
    os.umask(0o022)
    out.mkdir(parents=True, exist_ok=False)
    phases = []
    stage_reports = {}

    def phase(name, arguments):
        control = out / (name + "-control")
        control.mkdir(exist_ok=False)
        argv = [sys.executable, "-I", "-S", "-B", *map(str, arguments)]
        timeout = STAGES[name]["timeout"]
        save(control / "request-intent.json", dict(argv=argv, cwd=str(out),
             timeout_seconds=timeout, original_supervisor=SUPERVISOR))
        terminal = process.execute(argv, control, timeout, cwd=out, mirror_stderr=False)
        save(control / "terminal.json", terminal)
        phases.append(dict(name=name, terminal=terminal))
        print(json.dumps(dict(phase=name, exit_code=terminal.get("exit_code"),
              seconds=terminal.get("elapsed_seconds")), sort_keys=True), flush=True)
        need(terminal["started"] and terminal["exit_code"] == 0 and
             terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and
             not any(terminal.get(k) for k in BAD), "complete original stage " + name)

    def admitted(name, path):
        raw = read(path)
        report = json.loads(raw)
        wanted = STAGES[name]
        need(report["status"] == "PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION" and
             report["source"] == wanted["source"] and report["native"] == wanted["native"] and
             report["units"] == 31 and report["products_per_side"] == 66 and report["processes"] == 64 and
             report["external_call_sites"] == wanted["calls"] and
             report["original_global_patch_capacity"] == 32768,
             "complete original source/native/capacity admission " + name)
        need(report["all_inputs_whole_bytes_and_identity_rechecked"] and
             report["audit"] == dict(process_attempts=0, Torch_import_attempts=0) and
             not report["new_native_executed"] and not report["Torch_executed"],
             "complete independent physical admission " + name)
        return pin(raw)

    def current_stage(name, root):
        raw = read(root / "public-entry-report.json")
        report = json.loads(raw)
        wanted = STAGES[name]
        number = 3840 if name == "saved3840" else 3844
        need(report["status"] == "PASS_COMPLETE_FRESH%d_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION" % number and
             report["source"] == wanted["source"] and report["native"] == wanted["native"] and
             report["units"] == 31 and report["paired_products"] == 66 and
             report["compiler_linker_processes"] == 64 and report["external_call_sites"] == wanted["calls"] and
             report["all_original_phase_budgets_preserved"] and report["all_original_limits_preserved"] and
             report["all_inputs_unchanged"], "complete original stage producer " + name)
        need(report["physical_admission"] == str(root / "actual/admission.json") and
             report["admission_package"] == str(root / "admission-package"),
             "actual current stage output roots")
        admission = admitted(name, Path(report["physical_admission"]))
        need(admission == report["admission_report"], "entire stage physical report binding")
        read(Path(report["binary"]), wanted["native"], 0o500)
        stage_reports[name] = dict(entry_report=pin(raw), admission_report=admission,
                                  binary=report["binary"], source=wanted["source"], native=wanted["native"])
        return report

    try:
        parent = out / "parent3838"
        phase("parent3838", [entries["parent3838"], "--repository", repo, "--output", parent])
        parent_raw = read(parent / "report.json")
        parent_report = json.loads(parent_raw)
        need(parent_report["status"] == "PASS_COMPLETE_FRESH_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION" and
             parent_report["functions"] == 3838 and parent_report["source"] == STAGES["parent3838"]["source"] and
             parent_report["native"] == STAGES["parent3838"]["native"] and
             parent_report["units"] == 31 and parent_report["paired_products"] == 66 and
             parent_report["compiler_linker_processes"] == 64 and parent_report["all_inputs_unchanged"] and
             parent_report["original_limits"] == LIMITS and parent_report["original_child_timeout_seconds"] == 1200,
             "entire fresh public3838 parent")
        parent_j = parent / "admission/admission.json"
        parent_pin = admitted("parent3838", parent_j)
        need(parent_pin == parent_report["current_admission_report"] and
             parent_report["admission_report"] == str(parent_j), "entire parent physical report binding")
        read(Path(parent_report["binary"]), STAGES["parent3838"]["native"], 0o500)
        stage_reports["parent3838"] = dict(entry_report=pin(parent_raw), admission_report=parent_pin,
             binary=parent_report["binary"], source=STAGES["parent3838"]["source"], native=STAGES["parent3838"]["native"])
        basis = parent / "previous3837/parent/inputs/build-basis"
        canonical = parent / "previous3837/parent/canonical800.hepta"
        need(parent_report["basis"] == str(basis), "fresh complete parent build basis")
        common = ["--repository", repo, "--basis", basis, "--canonical", canonical]
        saved = out / "saved3840"
        phase("saved3840", [entries["saved3840"], *common, "--parent-actual", parent,
             "--parent-admission", parent_j, "--parent-admission-package", parent_report["admission_package"],
             "--output", saved])
        saved_report = current_stage("saved3840", saved)
        current = out / "current3844"
        phase("current3844", [entries["current3844"], *common, "--parent-actual", saved / "actual",
             "--parent-admission", saved_report["physical_admission"],
             "--parent-admission-package", saved_report["admission_package"], "--output", current])
        current_report = current_stage("current3844", current)
        for path, row in list(inputs.items()):
            read(Path(path), row, row["mode"])
        report = dict(schema="heptatorch.public3844.complete-portable-admitted-build.v1",
             status="PASS_COMPLETE_FRESH3844_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION",
             source=SOURCE, native=NATIVE, functions=3844, units=31, paired_products=66,
             compiler_linker_processes=64, external_call_sites=30931, repository_inputs=539,
             entry_source_files=4, candidate=pin(config_raw), original_limits=LIMITS,
             original_stage_timeout_seconds=config["stage_budgets"], original_child_timeout_seconds=1200,
             phases=phases, stages=stage_reports, inputs=inputs, all_inputs_unchanged=True,
             binary=current_report["binary"], source_root=current_report["source_root"],
             build_root=current_report["build_root"], basis=str(basis),
             source_package=current_report["source_package"],
             admission_package=current_report["admission_package"],
             admission_report=current_report["physical_admission"],
             all_original800_definitions_retained=True, runtime_objects_reused=False,
             Torch_executed=False, runtime_protocol_executed=False,
             numerical_qualification_granted=False, original35_qualified=False,
             full_PyTorch_rewrite_complete=False)
        save(out / "report.json", report)
        print(json.dumps({k: report[k] for k in ("status", "source", "native", "binary", "functions",
             "units", "paired_products", "compiler_linker_processes", "admission_report")}, sort_keys=True), flush=True)
    except BaseException:
        save(out / "failure.json", dict(status="FAIL_COMPLETE_PUBLIC3844_BUILD",
             error=traceback.format_exc(), phases=phases, completed_stages=stage_reports))
        raise


if __name__ == "__main__":
    main()
