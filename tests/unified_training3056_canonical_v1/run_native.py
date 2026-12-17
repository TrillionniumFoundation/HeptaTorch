#!/usr/bin/env python3
"""Run all four unchanged canonical populations against the actual H3056 image."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ADMISSION_LOCK = {"bytes":4910,"sha256":"1df2cb37763076fe1cd22234bf1fc18c3c5a68d7835bfd50a9e196240eb519d4"}
SOURCE = dict(bytes=9998305, sha256="7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397")
NATIVE = dict(bytes=11440128, sha256="76256b7f44d858eccae99e5a6b2d37739cc2faf02cf412d36837bd60595469d2")
COLD = dict(bytes=20733, sha256="7ca87a30724ec721a6691104425e57ee81b83dd3e04055d960411d2e70e5d996")
NATIVE_BUILD = dict(bytes=90930, sha256="39f4734c3189ee870a3c5212a1fed59628bda2b2aa5ce9fe483e329c64fb19d4")
SOURCE_LOCK = dict(bytes=9496, sha256="5071cb45419b1163633bb66808fbea75a0912e5faf97842506659de5b710a9e2")
RESOURCE = dict(bytes=7709, sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3")
PROCESS = dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
P8 = Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8")
P8_STATUS = "PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY"
D_LOCK = "/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/build/strict-oracle.lock"
S_LOCK = "/tmp/HeptaTorch-common2778-desktop-discovery-source-v1/HeptaTorch/build/strict-oracle.lock"
P8_OLD_OUT = 'OUT=Path("/tmp/HeptaTorch-common2778-P8-complete-readback-v1")'
GROUPS = (("partial44", "native.py", 44, "reference44"),
          ("errors20", "errors.py", 20, "reference20"),
          ("atomic44", "atomic.py", 44, "reference44"),
          ("controls6", "controls.py", 6, None))
BAD_PROCESS = ("timed_out", "forced_cleanup", "resource_violation", "execution_error",
               "cleanup_errors", "running_descendants_after_cleanup")

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def minimal(row):
    return dict(bytes=row["bytes"], sha256=row["sha256"])

def save(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")

def identity(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(), "ordinary full input: " + str(path))
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    b = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(a, key) == getattr(b, key) for key in fields), "input changed while read: " + str(path))
    return dict(bytes=b.st_size, sha256=digest, mode=stat.S_IMODE(b.st_mode), device=b.st_dev,
                inode=b.st_ino, links=b.st_nlink, mtime_ns=b.st_mtime_ns, ctime_ns=b.st_ctime_ns)

class Inputs:
    def __init__(self):
        self.files = {}
        self.trees = {}

    def add(self, path, expected=None):
        path = Path(path).absolute()
        row = identity(path)
        if expected is not None:
            need(minimal(row) == minimal(expected), "complete expected bytes: " + str(path))
            for key in ("mode", "device", "inode", "mtime_ns", "ctime_ns"):
                if key in expected:
                    need(row[key] == expected[key], "complete physical identity: " + str(path) + ":" + key)
        previous = self.files.get(str(path))
        need(previous is None or previous == row, "same input encountered twice: " + str(path))
        self.files[str(path)] = row
        return row

    def raw(self, path, expected=None):
        row = self.add(path, expected)
        raw = Path(path).read_bytes()
        need(pin(raw) == minimal(row) and identity(path) == row, "stable entire text: " + str(path))
        return raw

    def value(self, path, expected=None):
        return json.loads(self.raw(path, expected))

    def tree(self, path):
        path = Path(path).absolute()
        need(path.is_dir() and not path.is_symlink(), "whole ordinary input tree")
        rows = {}
        for directory, dirs, files in os.walk(path, followlinks=False):
            dirs.sort(); files.sort()
            base = Path(directory)
            for name in dirs:
                child = base / name
                need(not child.is_symlink(), "no input tree symlink")
                rows[child.relative_to(path).as_posix() + "/"] = dict(type="directory", mode=stat.S_IMODE(child.stat().st_mode))
            for name in files:
                child = base / name
                rows[child.relative_to(path).as_posix()] = dict(type="file", **self.add(child))
        self.trees[str(path)] = rows
        return rows

    def verify(self):
        after = {path: identity(path) for path in sorted(self.files)}
        need(after == self.files, "every complete source, reference, cold product and physical Oracle input unchanged")
        for root, expected in self.trees.items():
            current = {}
            for directory, dirs, files in os.walk(root, followlinks=False):
                dirs.sort(); files.sort()
                for name in dirs:
                    child = Path(directory) / name
                    need(not child.is_symlink(), "no after-tree symlink")
                    current[child.relative_to(root).as_posix() + "/"] = dict(type="directory", mode=stat.S_IMODE(child.stat().st_mode))
                for name in files:
                    child = Path(directory) / name
                    key = child.relative_to(root).as_posix()
                    need(str(child) in after, "no unbound new input file")
                    current[key] = dict(type="file", **after[str(child)])
            need(current == expected, "complete input tree census unchanged: " + root)
        return after

def module(path, name):
    before = identity(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(identity(path) == before, "entire imported source unchanged")
    return result

def profile():
    return dict(schema="heptatorch.unified3056.canonical114.explicit-native-budget.v1",
                startup_disk_bytes=6 << 30, disk_reserve_bytes=2 << 30,
                startup_memory_bytes=3 << 30, memory_reserve_bytes=2 << 30,
                group_output_cap_bytes=512 << 20, stop_before_group_bytes=480 << 20,
                sample_interval_seconds=2, timeout_seconds=600,
                explicit_new_outer_budget=True, inherited_original_runner_resource_profile=False,
                original_inner_120_second_reads_and_all_other_deadlines_unchanged=True,
                whole_original_process_cleanup_and_stream_predicates_unchanged=True,
                native_numeric_Owner_or_rollback_predicates_modified=False)

def process_ok(row, label):
    need(row.get("started") is True and row.get("exit_code") == 0
         and row.get("stdout_EOF") is True and row.get("stderr_EOF") is True
         and not any(row.get(name) for name in BAD_PROCESS), "complete actual process: " + label)
    need(row.get("termination_method") == "exact-PID-starttime-and-pidfd-signals",
         "complete original PID-incarnation cleanup: " + label)

def check_control(book, directory, row, resource, argv=None, limits=None, empty=False):
    directory = Path(directory)
    actual = book.value(directory / "runner.json")
    need(actual == row, "entire process receipt joined to actual original runner")
    process_ok(actual, str(directory))
    if argv is not None:
        need(actual["argv"] == argv, "exact actual child argv: " + str(directory))
    for stream in ("stdout", "stderr"):
        book.add(directory / ("runner." + stream),
                 dict(bytes=actual[stream + "_bytes"], sha256=actual[stream + "_sha256"]))
    if empty:
        need(actual["stderr_bytes"] == 0, "complete empty actual stderr")
    body, inverse = resource.derived_process()
    need(book.raw(directory / "complete-process-derived.py") == body
         and book.value(directory / "complete-process-inverse.json") == inverse,
         "full original process inverse for this actual invocation")
    resource_report = book.value(directory / "resource-report.json")
    need(resource_report["complete_original_process_inverse"] == inverse
         and resource_report["final_resource_violation"] is None
         and resource_report["actual_process_resource_violation"] is None, "entire stage resource terminal")
    if limits is not None:
        need(resource_report["profile"] == limits
             and actual["timeout_seconds"] == limits["timeout_seconds"], "exact declared stage profile")
    need(resource.violation(resource_report["initial"], resource_report["profile"]) is None
         and resource.violation(resource_report["final"], resource_report["profile"]) is None,
         "recorded actual initial and final reserves")
    return resource_report

def source_inputs(root, resources, book):
    lock = book.value(HERE / "native-admission-lock.json", ADMISSION_LOCK)
    need(lock["schema"] == "heptatorch.unified3056.canonical114.native-admission-lock.v1", "native admission schema")
    raw = book.raw(HERE / "source-lock.json", SOURCE_LOCK)
    source = json.loads(raw)
    need(source["candidate"]["source"] == SOURCE and source["candidate"]["native"] == NATIVE
         and source["candidate"]["cold_report"] == COLD
         and source["original_case_counts"] == dict(partial=44, errors=20, atomic=44, controls=6),
         "fixed complete original114 scope")
    expected = {**source["original_inputs"], **source["derived_files"], **lock["additional_source_inputs"]}
    for name, wanted in expected.items():
        book.add(root / name, wanted)
    need(len(source["original_inputs"]) == 22 and len(source["derived_files"]) == 5, "all original27 source inputs")
    need(root / "tests/unified_training3056_canonical_v1" == HERE, "actual canonical producer repository")
    book.add(Path(__file__).resolve())
    rp = resources / "tools/ci/common2699_original_groups_v1/resource.py"
    pp = resources / "tests/current_runtime_process.py"
    book.add(rp, RESOURCE); book.add(pp, PROCESS)
    resource = module(rp, "canonical114_original_resource")
    body, inverse = resource.derived_process()
    need(inverse["complete_original_file_inverse"] is True
         and inverse["original_bytes"] == PROCESS["bytes"]
         and inverse["original_sha256"] == PROCESS["sha256"], "complete original resource/process inverse")
    compile(body, str(pp), "exec", dont_inherit=True, optimize=0)
    ref_derivation = book.value(HERE / "reference-v2-derivation.json")
    original = book.raw(HERE / "run_reference.py", ref_derivation["original"])
    effective = original
    for edit in ref_derivation["edits"]:
        left, right = edit["before"].encode(), edit["after"].encode()
        need(effective.count(left) == edit["occurrences"] and right not in effective, "full reference-v2 forward")
        effective = effective.replace(left, right)
    need(effective == book.raw(HERE / "run_reference_v2.py", ref_derivation["effective"]), "whole reference-v2 actual source")
    for edit in reversed(ref_derivation["edits"]):
        left, right = edit["before"].encode(), edit["after"].encode()
        need(effective.count(right) == edit["occurrences"], "full reference-v2 inverse count")
        effective = effective.replace(right, left)
    need(effective == original, "every original reference coordinator byte restored")
    return lock, source, resource, inverse

def output_argument(argv, flag):
    need(argv.count(flag) == 1 and argv.index(flag) + 1 < len(argv), "one full actual argument: " + flag)
    return argv[argv.index(flag) + 1]

def cold_admission(cold_path, native, lock, book, resource):
    cold_path = Path(cold_path).absolute()
    cold_root = Path(lock["fixed_cold_root"])
    need(cold_path == cold_root / "report.json"
         and native == cold_root / "build/native", "explicit original H cold tree; no implicit relocation")
    for name, wanted in lock["fixed_cold_files"].items():
        book.add(cold_root / name, wanted)
    cold = book.value(cold_path, COLD)
    need(cold["status"] == "PASS_COMPLETE_COLD_BUILD_ONLY" and cold["functions"] == 3056
         and cold["units"] == 58 and cold["source"] == SOURCE and cold["native"] == NATIVE
         and cold["native_build_report"] == NATIVE_BUILD
         and cold["before"] == cold["after"] and len(cold["before"]) == 30
         and cold["all_complete_inputs_unchanged"] is True
         and cold["native_numerical_qualification"] is False, "full exact original cold terminal")
    for path, wanted in cold["before"].items():
        book.add(path, wanted)
    need(book.value(cold_root / "inputs-before.json") == cold["before"]
         and book.value(cold_root / "inputs-after.json") == cold["after"], "all original cold captured sources")
    need(output_argument(cold["process"]["argv"], "--output") == str(native.parent), "original H cold argv/output")
    check_control(book, cold_root / "control", cold["process"], resource, empty=True)
    outer = book.value(native.parent / "build.json", cold["outer_build_report"])
    need(outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and outer["functions"] == 3056
         and outer["units"] == 58 and outer["native_executed"] is False
         and outer["runtime_qualified"] is False, "entire original cold driver report")
    for key in ("builder", "parent", "source", "native", "native_build", "source_admission", "original_driver"):
        book.add(outer[key]["path"], outer[key])
    for row in outer["tools"].values():
        book.add(row["path"], row)
    derivation = outer["whole_original_driver_inverse"]
    original_driver = book.raw(outer["original_driver"]["path"], derivation["original"])
    effective = original_driver
    for edit in derivation["edits"]:
        left, right = edit["before"].encode(), edit["after"].encode()
        need(effective.count(left) == edit["occurrences"] and right not in effective, "whole actual original cold driver forward")
        effective = effective.replace(left, right)
    need(pin(effective) == derivation["effective"], "entire actual effective cold driver")
    for edit in reversed(derivation["edits"]):
        left, right = edit["before"].encode(), edit["after"].encode()
        need(effective.count(right) == edit["occurrences"], "whole actual original cold driver inverse")
        effective = effective.replace(right, left)
    need(effective == original_driver and derivation["complete_original_file_inverse"]
         and derivation["all_compiler_linker_source_partition_stack_ABI_checks_preserved"]
         and derivation["all_fresh_object_and_process_predicates_preserved"], "every original cold-build predicate preserved")
    need([row["name"] for row in outer["processes"]] == ["partition", "native"], "both complete original cold phases")
    for row in outer["processes"]:
        need(row["exit_code"] == 0 and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and not row["timed_out"] and row["stderr"]["bytes"] == 0, "entire original partition/native process")
        for stream in ("stdout", "stderr"):
            book.add(row[stream]["path"], row[stream])
    build = book.value(native / "build.json", NATIVE_BUILD)
    need(build["schema"] == "heptatorch.complete-runtime-build.v1" and build["status"] == "PASS_NATIVE_BUILD_ONLY"
         and build["functions"] == build["complete_core_bodies_matched"] == 3056
         and build["units_planned"] == len(build["units"]) == 58 and len(build["processes"]) == 59
         and build["source_sha256"] == SOURCE["sha256"] and build["native_sha256"] == NATIVE["sha256"]
         and build["native_bytes"] == NATIVE["bytes"] and build["objects_reused"] is False
         and build["all_inputs_unchanged"] is True and build["link_exit"] == 0
         and build["result_executable_executed"] is False and build["torch_executed"] is False,
         "all original actual58 cold objects and59 processes")
    book.add(native / "runtime.hepta", SOURCE); book.add(native / "heptatorch", NATIVE)
    for path, wanted in build["inputs"].items():
        book.add(path, wanted)
    manifest = book.value(native.parent / "source/manifest.json")
    need(book.add(native.parent / "source/manifest.json")["sha256"] == build["manifest_sha256"]
         and manifest["runtime"]["sha256"] == SOURCE["sha256"] and manifest["runtime"]["functions"] == 3056
         and len(manifest["units"]) == 58, "complete actual partition manifest")
    names = [row["name"] for row in build["units"]]
    need(len(set(names)) == 58 and [row["name"] for row in manifest["units"]] == names
         and [row["name"] for row in build["processes"]] == names + ["link"], "entire source/object/stream bijection")
    for unit, declaration, process in zip(build["units"], manifest["units"], build["processes"]):
        name = unit["name"]
        need(re.fullmatch(r"[A-Za-z0-9_]+", name) and unit["compiler_exit"] == 0
             and unit["compiler_stderr_bytes"] == 0
             and unit["source_sha256"] == declaration["sha256"] == process["input_sha256"],
             "full actual unit declaration")
        book.add(native.parent / "source" / declaration["path"],
                 dict(bytes=process["input_bytes"], sha256=unit["source_sha256"]))
        book.add(native / (name + ".hepta"), dict(bytes=process["input_bytes"], sha256=unit["source_sha256"]))
        book.add(native / (name + ".o"), dict(bytes=unit["object_bytes"], sha256=unit["object_sha256"]))
        need(process["stdout_bytes"] == unit["object_bytes"] and process["stdout_sha256"] == unit["object_sha256"],
             "full compiler stream equals fresh object")
    for process in build["processes"]:
        name = process["name"]
        need(process["started"] is True and process["exit_code"] == 0
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and process["stderr_bytes"] == 0 and not any(process.get(key) for key in BAD_PROCESS),
             "whole actual compile/link stream")
        book.add(native / (name + ".stderr"), dict(bytes=process["stderr_bytes"], sha256=process["stderr_sha256"]))
    link = build["processes"][-1]
    book.add(native / "link.request.bin", dict(bytes=link["input_bytes"], sha256=link["input_sha256"]))
    need(dict(bytes=link["stdout_bytes"], sha256=link["stdout_sha256"]) == NATIVE, "actual link stream is current entire ELF")
    limits, stack = build["limits"], build["stack"]
    need(stack["maximum_path_bytes"] <= limits["stack_path_bytes"]
         and stack["required_stack_bytes"] <= limits["stack_bytes"]
         and stack["required_stack_bytes"] == stack["maximum_path_bytes"] + stack["reserved_helper_and_startup_bytes"]
         and build["native_bytes"] <= limits["image_bytes"] and len(names) <= limits["objects"],
         "unchanged actual full ABI/stack/image bounds")
    book.tree(cold_root)
    return dict(cold_report=COLD, native_build_report=NATIVE_BUILD, source=SOURCE, native=NATIVE,
                original_cold_inputs=len(cold["before"]), native_inputs=len(build["inputs"]),
                units=58, compile_link_processes=59, original_H_cold_tree=str(cold_root),
                no_new_build_or_numerical_qualification_in_admission=True)

def shared_lock_receipt(value):
    need(value["exclusive"] is True and value["created"] is False
         and value["mandatory_original_D_path"] == D_LOCK, "actual existing shared Oracle lock")
    rows = value["locks"]
    paths = [row["path"] for row in rows]
    need(len(paths) == len(set(paths)) and D_LOCK in paths and set(paths) <= {D_LOCK, S_LOCK},
         "exact mandatory D and optional S lock set")
    need(rows == sorted(rows, key=lambda row: (row["device"], row["inode"], row["path"])), "original ordered physical lock acquisition")
    seen = set()
    for row in rows:
        key = row["device"], row["inode"]
        need(row["exclusive"] is True and row["created"] is False
             and row["shared_inode_already_locked"] is (key in seen), "same-inode lock deduplication")
        seen.add(key)
    need(value["unique_locked_inodes"] == len(seen)
         and value["absent_legacy_paths"] == ([] if S_LOCK in paths else [S_LOCK]),
         "absent S recorded without inventing a lock")
    return value

def check_reference_population(value, cases, case_raw, expected_schema, count):
    need(value["schema"] == expected_schema and value["status"] == "PASS"
         and value["cases"] == len(value["rows"]) == len(cases) == count and value["failed"] == []
         and [row["name"] for row in value["rows"]] == [row["name"] for row in cases]
         and value["case_source"] == pin(case_raw), "whole original actual reference population")
    checks = value["oracle_provenance"]["checks"]
    need(value["oracle_provenance"]["status"] == "PASS" and len(checks) == 11
         and all(flag is True for flag in checks.values()), "all original eleven provenance checks")
    need(value["actual_PyTorch_reference_executed"] is True and value["native_executed"] is False
         and value["cpu_capability"] == "AVX2" and value["threads"] == 1, "actual fixed physical Oracle scope")

def reference_source_paths(check_argv, captured, source, lock):
    """Bind the recorded producer HERE separately from its original-input repository."""
    need(len(check_argv) == 9 and check_argv[1:4] == ["-I", "-S", "-B"]
         and check_argv[5] == "--repository" and check_argv[7] == "--output",
         "complete original source-check invocation")
    ref_repository = Path(check_argv[6])
    checker = Path(check_argv[4])
    need(ref_repository.is_absolute() and checker.is_absolute() and checker.name == "check.py",
         "actual absolute original-input repository and checker")
    ref_here = checker.parent
    expected = {str(ref_repository / path): wanted
                for path, wanted in {**source["original_inputs"], **source["derived_files"]}.items()}
    prefix = "tests/unified_training3056_canonical_v1/"
    need(all(path.startswith(prefix) and "/" not in path[len(prefix):]
             for path in lock["additional_source_inputs"]), "all fixed coordinator-local source names")
    for path, wanted in lock["additional_source_inputs"].items():
        absolute = str(ref_here / path[len(prefix):])
        need(absolute not in expected, "distinct actual source namespaces")
        expected[absolute] = wanted
    for suffix, wanted in (("/tools/ci/common2699_original_groups_v1/resource.py", RESOURCE),
                           ("/tests/current_runtime_process.py", PROCESS)):
        matches = [(path, row) for path, row in captured.items() if path.endswith(suffix)]
        need(len(matches) == 1 and matches[0][1] == wanted, "one entire actual reference supervisor input")
        path, row = matches[0]
        need(path not in expected, "distinct actual supervisor input")
        expected[path] = row
    need(captured == expected and len(expected) == 35,
         "all original27, six actual HERE files and two actual supervisors, with no missing or extra source")
    return ref_repository, ref_here

def reference_admission(reference_root, expected_report, book, resource, source, lock):
    root = Path(reference_root)
    report = book.value(root / "report.json", expected_report)
    need(report["schema"] == lock["reference_schema"] and report["status"] == lock["reference_success"]
         and report["cases44"] == 44 and report["cases20"] == 20
         and report["all_source_inputs_unchanged"] is True and report["original_eleven_provenance_checks_unchanged"] is True
         and report["actual_Torch_executed"] is True and report["native_executed"] is False
         and report["explicit_AVX2_exec_launcher"] is True and report["mandatory_shared_oracle_lock_D"] is True,
         "actual completed reference-v2 only, with mandatory caller-supplied whole report identity")
    processes = report["processes"]
    need(set(processes) == {"source-check", "P8-before", "reference44", "reference20", "P8-after"}, "all five original reference phases")
    before = book.value(root / "inputs-before.json"); after = book.value(root / "inputs-after.json")
    need(before == after, "complete original reference source before/after")
    for path, wanted in before.items():
        book.add(path, wanted)
    check_argv = processes["source-check"]["argv"]
    ref_repository, ref_here = reference_source_paths(check_argv, before, source, lock)
    ref_profile = dict(schema="heptatorch.unified3056.fresh-canonical-reference-budget.v1",
                       startup_disk_bytes=3 << 30, disk_reserve_bytes=2 << 30,
                       startup_memory_bytes=3 << 30, memory_reserve_bytes=2 << 30,
                       group_output_cap_bytes=128 << 20, stop_before_group_bytes=120 << 20,
                       sample_interval_seconds=2, timeout_seconds=240)
    for name in ("source-check", "P8-before", "reference44", "reference20", "P8-after"):
        local = dict(ref_profile, timeout_seconds=60 if name == "source-check" else 240)
        check_control(book, root / ("control-" + name), processes[name], resource, limits=local,
                      empty=name not in ("reference44", "reference20"))
    need(check_argv[1:] == ["-I", "-S", "-B", str(ref_here / "check.py"), "--repository", str(ref_repository),
                            "--output", str(root / "source-check")], "complete actual original reference source-check argv")
    source_check = book.value(root / "source-check/report.json")
    need(source_check["status"] == "PASS_COMPLETE_ORIGINAL_TEST_INVERSES_AND_FOUR_ACTUAL_HELP"
         and source_check["inputs_before"] == source_check["inputs_after"] == {**source["original_inputs"], **source["derived_files"]}
         and len(source_check["whole_file_inverses"]) == len(source_check["actual_help"]) == 4
         and source_check["all_inputs_unchanged"] is True, "all original inverse and real help checks before reference")
    shared_lock_receipt(book.value(root / "oracle-lock.json"))
    p8_values = {}
    original = book.raw(ref_repository / "tools/diagnostics/f64_nan_operand_order_v1/original-P8-reader.py")
    for phase in ("before", "after"):
        name = "P8-" + phase
        replacement = "OUT=Path(" + json.dumps(str(root / name)) + ")"
        need(original.count(P8_OLD_OUT.encode()) == 1 and replacement.encode() not in original, "single original P8 output specialization")
        effective = original.replace(P8_OLD_OUT.encode(), replacement.encode())
        need(book.raw(root / (name + ".py")) == effective
             and effective.replace(replacement.encode(), P8_OLD_OUT.encode()) == original, "entire physical Oracle reader inverse")
        inverse = book.value(root / (name + "-inverse.json"))
        need(inverse["original"] == pin(original) and inverse["effective"] == pin(effective)
             and inverse["before"] == P8_OLD_OUT and inverse["after"] == replacement and inverse["occurrences"] == 1
             and inverse["whole_original_inverse"] is True
             and inverse["all_12567_physical_members_and_three_loaded_members_unchanged"] is True, "complete recorded P8 inverse")
        need(processes[name]["argv"][1:] == ["-I", "-B", str(root / (name + ".py"))], "actual complete physical-reader argv")
        value = book.value(root / name / "report.json", report["P8_" + phase])
        need(value["status"] == P8_STATUS and value["complete_installed_members"] == 12567
             and value["complete_installed_bytes"] == 751277549 and value["original_wheel_members"] == 13337
             and value["all_inputs_unchanged"] is True and value["Torch_imports"] == 0
             and value["native_executed"] is False and len(value["original_eleven_checks"]) == 11
             and all(flag is True for flag in value["original_eleven_checks"].values()), "entire original physical Oracle readback")
        for path, wanted in value["inputs"].items():
            book.add(path, wanted)
        p8_values[phase] = value
    for key in ("interpreter", "original_installation_report", "original_eleven_checks",
                "whole_wheel", "loaded_members", "actual_dependency_metadata_effects", "inputs"):
        need(p8_values["before"][key] == p8_values["after"][key], "physical Oracle before/after identity: " + key)
    # Use the exact original installed-file identity implementation, with every row.
    physical = p8_values["after"]["inputs"]
    identity_path = P8 / "source/tests/rankn_float_unary_v1/reference_identity.py"
    need(str(identity_path) in physical, "original complete installed-file reader captured")
    book.add(identity_path, physical[str(identity_path)])
    original_identity = module(identity_path, "canonical114_original_physical_identity")
    verification = book.value(P8 / "verification/report.json", physical[str(P8 / "verification/report.json")])
    need(verification["status"] == "PASS_COMPLETE_FIXED_ORACLE_INSTALLATION"
         and verification["fresh_install"] is True and verification["copied_old_environment"] is False
         and verification["full_wheel_crc_verified"] is True and verification["full_wheel_member_count"] == 13337
         and verification["immutable_installed_members"] == 12567
         and verification["oracle_provenance"]["checks"] == p8_values["after"]["original_eleven_checks"],
         "complete original P8 installation rather than projected metadata")
    left = P8 / "verification/installed-before.json"; right = P8 / "verification/installed-after.json"
    need(original_identity.file_identity(left) == verification["complete_installed_before"]
         and original_identity.file_identity(right) == verification["complete_installed_after"], "whole stored installation inventories")
    inventory = book.value(left); second = book.value(right)
    need(inventory == second and len(inventory) == 12567, "every complete original installed before/after row")
    for row in inventory.values():
        need(original_identity.file_identity(row["path"]) == row, "current physical installed member checked by entire original reader")
        book.add(row["path"])
    for row in verification["loaded_members_after"].values():
        need(original_identity.file_identity(row["path"]) == row, "current entire original loaded member")
    need(verification["loaded_members_before"] == verification["loaded_members_after"]
         and len(verification["loaded_members_after"]) == 3, "all three original loaded member identities")
    for key in ("maps_before", "maps_after", "whole_wheel"):
        row = verification[key]
        need(original_identity.file_identity(row["path"]) == row, "whole original maps or wheel")
    references = {}
    for name, path, count, schema in (
            ("reference44", "tests/f64_unary_input_matmul_v1", 44, "heptatorch.f64-unary-input-matmul.reference.v1"),
            ("reference20", "tests/f64_partial_matmul_v1", 20, "heptatorch.f64-partial-matmul.error-reference.v1")):
        cases_name = "cases.json" if count == 44 else "error-cases.json"
        case_raw = book.raw(ref_repository / path / cases_name)
        cases = json.loads(case_raw)["cases"]
        value = book.value(root / name / "reference.json", report[name])
        check_reference_population(value, cases, case_raw, schema, count)
        original_argv = [str(P8 / "environment/bin/python"), "-I", "-B", str(ref_repository / path / "reference.py"),
                         "--oracle-repo", str(P8 / "source"), "--output", str(root / name)]
        need(value["actual_argv"] == original_argv and value["actual_entry_argv"] == original_argv[3:],
             "actual execv child argv preserved without rewriting")
        outer_argv = processes[name]["argv"]
        need(outer_argv[1:] == ["-I", "-S", "-B", str(ref_here / "oracle_env.py"), original_argv[0], *original_argv[3:]],
             "actual environment launcher and exact original child arguments")
        need(value["original_oracle_source"] == minimal(book.add(P8 / "source/tests/pytorch_oracle.py"))
             and value["original_oracle_import_argv"] == [str(P8 / "source/tests/pytorch_oracle.py"),
                 str(root / name / "unused-native"), str(root / name / "provenance-failure.json"),
                 str(P8 / "source/compatibility/pytorch-oracle-lock.json")], "complete original oracle import")
        references[name] = dict(path=str(root / name / "reference.json"), pin=report[name], cases=count,
                                names=[row["name"] for row in cases])
    need("torch" not in sys.modules and "numpy" not in sys.modules, "native coordinator did not import Oracle")
    book.tree(root)
    return dict(report=expected_report, reference_root=str(root), references=references,
                existing_P8_before_and_after_entire_original_readers_joined=True,
                current_all12567_members_checked_with_original_identity_reader=True,
                original_eleven_provenance_checks_unchanged=True,
                original_full44_and20_actual_argv_preserved=True, new_Torch_execution=False)

def plan(root, native, reference_root, out):
    support = root / "tests/f64_clone_input_matmul54_native_v1"
    result = []
    for name, script, count, ref in GROUPS:
        argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), "--build", str(native),
                "--support", str(support), "--output", str(out / name)]
        if ref is not None:
            argv += ["--reference", str(reference_root / ref / "reference.json")]
        need("--limit" not in argv and "--only-errors" not in argv, "complete unfiltered original population")
        result.append(dict(name=name, original_cases=count, argv=argv, timeout_seconds=600,
                           reference_population=ref, output=str(out / name)))
    return result

def transport_join(directory, expected_frames, native_pid=None):
    frames_raw = (directory / "frames.json").read_bytes()
    frames = json.loads(frames_raw)
    transport_raw = (directory / "raw/transport.json").read_bytes()
    transport = json.loads(transport_raw)
    need(len(frames) == transport["frames"] == len(transport["rows"]) == expected_frames
         and transport["exit_code"] == 0 and transport["responses_before_stdin_eof"] is True
         and transport["executable_sha256"] == NATIVE["sha256"], "complete native transport terminal")
    if native_pid is not None:
        need(transport["pid"] == native_pid, "actual native PID joined to row")
    archives = {}
    with (directory / "raw/requests.frames.bin").open("rb") as requests, \
         (directory / "raw/responses.frames.bin").open("rb") as responses:
        for index, (frame, trans) in enumerate(zip(frames, transport["rows"]), 1):
            need(frame["frame"] == trans["frame"] == index and trans["pid"] == transport["pid"]
                 and trans["stdin_open"] is True, "every complete native frame in order")
            for stream, magic, key in ((requests, b"HTOWNR01", "request"), (responses, b"HTOWNS01", "response")):
                header = stream.read(16)
                need(len(header) == 16, "complete actual transport header")
                found, size = struct.unpack("<8sQ", header)
                need(found == magic and 32 <= size <= 1 << 20, "original complete frame bounds")
                body = stream.read(size)
                need(len(body) == size and pin(body) == frame[key], "all original raw packet bytes")
                if key == "response":
                    need(trans["response_bytes"] == size, "complete response length")
            for side in ("before", "after"):
                owner = frame[side]
                path = Path(owner["archive"]["path"])
                need(path.parent == directory / "owners" and path.name == owner["raw"]["sha256"] + ".gz"
                     and owner["length"] == owner["raw"]["bytes"] and owner["live"] == 1
                     and 0 <= owner["length"] <= 64 << 20, "complete original Owner endpoints and exact archive path")
                if str(path) not in archives:
                    archives[str(path)] = identity(path)
                need(minimal(archives[str(path)]) == minimal(owner["archive"]), "every complete original Owner archive")
            if frame["status"]:
                need(frame["before"] == frame["after"], "complete original normal-request rollback")
        need(requests.read(1) == b"" and responses.read(1) == b"", "both complete native raw transport EOF")
    return dict(frames=expected_frames, complete_owner_endpoints=2 * expected_frames,
                native_pid=transport["pid"], actual_exit_code=0,
                full_raw_requests_responses_read=True, both_raw_stream_EOF=True,
                complete_original_Observer_verified_Owner_archives=len(archives),
                new_independent_numerical_replay_claimed=False,
                frames_file=pin(frames_raw), transport_file=pin(transport_raw))

def check_group(name, directory, references, case44, case20, support):
    raw = (directory / "report.json").read_bytes(); report = json.loads(raw)
    wanted = next(row for row in GROUPS if row[0] == name)
    count, ref = wanted[2:]
    need(report["status"] == "PASS" and report["cases"] == len(report["rows"]) == count
         and report["source"] == SOURCE and report["native"] == NATIVE
         and report["native_executed"] is True and report["full_pytorch_rewrite_complete"] is False,
         "complete actual original group: " + name)
    joins = []
    if name == "controls6":
        need(report["schema"] == "heptatorch.f64-partial-matmul.packet-controls.v1", "complete packet controls schema")
        expected = ("invalid-retain-before-effects", "equal-numel-wrong-seed-shape",
                    "success58-ordinary-failed-suffix-rolls-back", "atomic57-saved-mismatch",
                    "partial-error-commits-prefix-and-stops-suffix", "original-f32-partial-fallback")
        need([row["name"] for row in report["rows"]] == list(expected)
             and all(row["status"] == "PASS" for row in report["rows"]), "all six complete original packet controls")
        for row, status in zip(report["rows"][:4], (7, 2, 7, 6)):
            need(row["header_status"] == status and row["whole_owner_rollback"] is True, "original full rollback control")
        partial = report["rows"][4]
        need(partial["header_status"] == 0 and partial["runtime_error"] == 6
             and partial["response_records"] == 2 and partial["input_records"] == 3, "original committed-prefix error control")
        need(report["rows"][5]["payload"] == [0, 2, 1, 0], "unchanged complete F32 fallback")
        for leaf in ("packet", "f32-fallback"):
            frame_count = len(json.loads((directory / leaf / "frames.json").read_bytes()))
            joins.append(transport_join(directory / leaf, frame_count))
        need(report["f64_final_lifetime"] and report["f32_final_lifetime"], "both complete original lifecycle reports")
    else:
        schema = {"partial44": "heptatorch.f64-partial-matmul.native.v1",
                  "errors20": "heptatorch.f64-partial-matmul.error-native.v1",
                  "atomic44": "heptatorch.f64-unary-input-matmul.native.v1"}[name]
        cases = case20 if name == "errors20" else case44
        need(report["schema"] == schema and report["full_scope"] == count and report["diagnostic_prefix"] is False
             and report["failed"] == [] and report["build"] == NATIVE_BUILD
             and report["reference"] == references[ref]["pin"]
             and report["support"] == support and report["exact_logical_and_storage_bits"] is True
             and report["exact_layout_and_versions"] is True
             and [row["name"] for row in report["rows"]] == [row["name"] for row in cases], "entire unfiltered original runner result")
        for index, row in enumerate(report["rows"]):
            need(row["status"] == "PASS" and row["differences"] == [] and row["error"] is None
                 and row["native_exit_code"] == 0 and not row.get("cleanup_errors") and not row.get("finish_error")
                 and row["complete_owner_lifetime"], "complete original per-case numerical and lifetime result")
            need(json.loads((directory / ("%02d" % index) / "result.json").read_bytes()) == row, "entire original per-case report")
            need(row["owners"] == 2 * row["frames"], "all before/after Owner endpoints")
            joins.append(transport_join(directory / ("%02d" % index), row["frames"], row["actual_native_pid"]))
        if name == "atomic44":
            expected_mismatches = [row["name"] for row in cases if row["guard"] and row["guard"]["status"]]
            need(len(expected_mismatches) == 8 and report["original_complete_owner_rollback"] is True
                 and report["pytorch_error_side_effects_matched"] is False
                 and report["error_state_mismatch_cases"] == expected_mismatches
                 and [row["name"] for row in report["rows"] if row.get("pytorch_error_state_differences")] == expected_mismatches,
                 "all eight original atomic57 PyTorch error-state differences explicitly retained")
        else:
            need(report["original_complete_owner_lifetime"] is True
                 and report["initial_pytorch_error_gradient_effects_matched"] is True
                 and report["atomic_opcode57_unchanged"] is True and report["runtime_error_opcode58"] is True,
                 "all original partial/error predicates")
    need(report["frames"] == sum(row["frames"] for row in joins)
         and report["complete_owner_endpoints"] == sum(row["complete_owner_endpoints"] for row in joins),
         "complete report/packet/Owner population join")
    return dict(report=pin(raw), cases=count, frames=report["frames"],
                complete_owner_endpoints=report["complete_owner_endpoints"], native_sessions=len(joins),
                complete_transport_joins=joins,
                atomic_error_state_mismatches_retained=report.get("error_state_mismatch_cases", []),
                original_full_report_preserved=True)

def parser():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--resource-repository", type=Path, required=True)
    p.add_argument("--build", type=Path, required=True, help="the original H3056 build/native directory")
    p.add_argument("--cold-report", type=Path, required=True, help="the exact original 20733-byte H cold report")
    p.add_argument("--reference-root", type=Path, required=True, help="a completed fresh reference v2 root")
    p.add_argument("--reference-report-bytes", type=int, required=True)
    p.add_argument("--reference-report-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    return p

def main():
    args = parser().parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "isolated complete native coordinator")
    need("torch" not in sys.modules and "numpy" not in sys.modules, "no numerical reference execution in native coordinator")
    need(args.reference_report_bytes > 0 and re.fullmatch("[0-9a-f]{64}", args.reference_report_sha256), "mandatory actual reference report identity")
    root = args.repository.resolve(strict=True); resources = args.resource_repository.resolve(strict=True)
    native = args.build.resolve(strict=True); reference = args.reference_root.resolve(strict=True)
    cold_path = args.cold_report.absolute(); out = args.output.absolute()
    for protected in (root, resources, native.parent.parent, reference):
        need(out != protected and not out.is_relative_to(protected), "fresh output outside every input tree")
    need(out.parent.is_dir() and not out.exists(), "fresh isolated native114 output")
    out.mkdir(mode=0o700)
    started = time.monotonic(); book = Inputs()
    report = dict(schema="heptatorch.unified3056.canonical114.complete-native.v1", status="RUNNING",
                  expected_original_cases=dict(partial44=44, errors20=20, atomic44=44, controls6=6),
                  processes={}, groups={}, failures=[], actual_native_stage_attempts=[],
                  new_Torch_execution=False, new_cold_build=False, full_pytorch_rewrite_complete=False,
                  global_runtime_qualified=False, original_group_sources_modified=False)
    resource = None; limits = profile(); before_saved = False
    try:
        lock, source, resource, inverse = source_inputs(root, resources, book)
        first = resource.observation(out, out)
        save(out / "startup-resource.json", dict(profile=limits, actual=first))
        need(resource.violation(first, limits, startup=True) is None, "explicit new complete114 startup admission")
        save(out / "original-process-inverse.json", inverse)
        report["cold_admission"] = cold_admission(cold_path, native, lock, book, resource)
        expected_ref = dict(bytes=args.reference_report_bytes, sha256=args.reference_report_sha256)
        report["reference_admission"] = reference_admission(reference, expected_ref, book, resource, source, lock)
        save(out / "inputs-before.json", book.files)
        save(out / "input-trees-before.json", book.trees); before_saved = True
        cases44 = json.loads(book.raw(root / "tests/f64_unary_input_matmul_v1/cases.json"))["cases"]
        cases20 = json.loads(book.raw(HERE / "error-cases.json"))["cases"]
        support_directory = root / "tests/f64_clone_input_matmul54_native_v1"
        support = {path.name: minimal(book.add(path)) for path in sorted(support_directory.glob("*.py"))}
        need(set(support) == {Path(path).name for path in source["original_inputs"] if path.startswith("tests/f64_clone_input_matmul54_native_v1/")},
             "only the complete original support population")
        execution_plan = plan(root, native, reference, out); save(out / "plan.json", execution_plan)
        checker_argv = [sys.executable, "-I", "-S", "-B", str(HERE / "check.py"),
                        "--repository", str(root), "--output", str(out / "source-check")]
        receipt = resource.execute(checker_argv, out / "control-source-check", 600, out, out, limits)
        report["processes"]["source-check"] = receipt
        check_control(Inputs(), out / "control-source-check", receipt, resource, checker_argv, limits, True)
        check = json.loads((out / "source-check/report.json").read_bytes())
        need(check["status"] == "PASS_COMPLETE_ORIGINAL_TEST_INVERSES_AND_FOUR_ACTUAL_HELP"
             and check["all_inputs_unchanged"] is True and len(check["whole_file_inverses"]) == len(check["actual_help"]) == 4,
             "complete four original runner inverses and actual help")
        save(out / "full-source-check-pin.json", minimal(identity(out / "source-check/report.json")))
        for stage in execution_plan:
            name = stage["name"]; group_failure = None
            try:
                need(resource.violation(resource.observation(out, out), limits) is None, "unchanged running reserves before " + name)
                report["actual_native_stage_attempts"].append(name)
                receipt = resource.execute(stage["argv"], out / ("control-" + name), 600, out, out, limits)
                report["processes"][name] = receipt
                check_control(Inputs(), out / ("control-" + name), receipt, resource, stage["argv"], limits, True)
                report["groups"][name] = check_group(name, out / name, report["reference_admission"]["references"],
                                                    cases44, cases20, support)
                save(out / (name + "-complete-join.json"), report["groups"][name])
            except Exception:
                group_failure = dict(group=name, traceback=traceback.format_exc())
                path = out / ("control-" + name) / "runner.json"
                if path.is_file():
                    report["processes"][name] = json.loads(path.read_bytes())
                result = out / name / "report.json"
                if result.is_file():
                    group_failure["complete_original_report"] = minimal(identity(result))
                save(out / (name + "-failure.json"), group_failure)
                report["failures"].append(group_failure)
            print(json.dumps(dict(stage=name, status="PASS_COMPLETE_ORIGINAL_GROUP" if group_failure is None else "FAIL_ORIGINAL_GROUP_RETAINED")), flush=True)
            # A numerical rejection does not omit another original group. A resource
            # violation stops safely, retaining every completed/partial original.
            actual = resource.observation(out, out)
            if resource.violation(actual, limits) is not None:
                need(False, "actual original running resource guard after " + name)
        need(report["actual_native_stage_attempts"] == [stage["name"] for stage in execution_plan]
             and not report["failures"] and set(report["groups"]) == {stage["name"] for stage in execution_plan},
             "every entire original group must pass before complete114")
        after = book.verify(); save(out / "inputs-after.json", after)
        final = resource.observation(out, out)
        need(resource.violation(final, limits) is None, "complete final native114 reserve")
        raw_outputs = Inputs(); raw_outputs.tree(out)
        save(out / "complete-output-files.json", dict(schema="heptatorch.unified3056.canonical114.complete-original-output-census.v1",
             files=raw_outputs.files, later_coordinator_files=["complete-output-files.json", "report.json"],
             all_original_group_reports_raw_streams_and_Owner_archives_included=True))
        final = resource.observation(out, out)
        need(resource.violation(final, limits) is None, "reserves after complete original output census")
        report.update(status="PASS_ORIGINAL114_WITH_ATOMIC57_PYTORCH_ERROR_STATE_DIFFERENCES_RETAINED",
                      cases=sum(row["cases"] for row in report["groups"].values()),
                      frames=sum(row["frames"] for row in report["groups"].values()),
                      complete_owner_endpoints=sum(row["complete_owner_endpoints"] for row in report["groups"].values()),
                      native_sessions=sum(row["native_sessions"] for row in report["groups"].values()),
                      all_inputs_unchanged=True, exact_full_reference_reports_used=True,
                      original_numeric_layout_Owner_error_lifetime_predicates_unchanged=True,
                      atomic57_PyTorch_error_state_mismatch_cases=report["groups"]["atomic44"]["atomic_error_state_mismatches_retained"],
                      independent_new_pure_numerical_replay=False, explicit_outer_resource_profile=limits,
                      final_resource=final)
        need(report["cases"] == 114 and report["native_sessions"] == 110
             and len(report["atomic57_PyTorch_error_state_mismatch_cases"]) == 8, "complete114 original population boundary")
        return 0
    except BaseException:
        report.update(status="FAIL_COMPLETE_ORIGINAL114_RETAINED", traceback=traceback.format_exc())
        if before_saved and not (out / "inputs-after.json").exists():
            try:
                save(out / "inputs-after.json", book.verify())
                report["all_inputs_unchanged"] = True
            except BaseException:
                report["input_after_failure"] = traceback.format_exc()
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        report["source_and_ELF"] = dict(source=SOURCE, native=NATIVE, fixed_H_cold_report=COLD)
        save(out / "report.json", report)
        print(json.dumps({key: report.get(key) for key in ("status", "cases", "frames", "complete_owner_endpoints", "native_sessions", "elapsed_seconds")}), flush=True)

if __name__ == "__main__":
    raise SystemExit(main())
