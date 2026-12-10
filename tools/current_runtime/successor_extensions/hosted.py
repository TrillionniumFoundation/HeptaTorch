#!/usr/bin/env python3
"""Cold-build, configure and execute the complete 1009/full33 successor gate.

This is orchestration only. The existing source, physical-build and numerical
readers retain their complete predicates. No historical result is imported.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNTIME = HERE.parent
SOURCE = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
IMAGE = "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"
PARENT_PROJECT = "60dda13468a0a41936368c16678ed3118ba633e050c38294016e7a8c91bfc212"
PROFILE_READER = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
SUITE_STATUSES = {
    name: "PASS" if name in {"unary", "square", "reciprocal-strided"} else "SCOPED_PASS"
    for name in (
        "half-scalar", "unary", "half-rank2", "half-transpose", "qualify", "mixed",
        "retain", "seed_layouts", "square", "square-seed-layouts",
        "reciprocal-autograd", "reciprocal-strided", "reciprocal-seed-layouts",
        "half-rounding", "half-sign", "half-square", "half-reciprocal", "half-sqrt",
        "empty-f32-view", "direct-half-view", "half-view-arithmetic",
        "half-view-unary", "half-view-sqrt", "half-view-abs", "half-sigmoid",
        "half-tanh", "half-exp", "half-log", "leaky-relu-f32",
        "clamp-activations-f32", "parameterized-hardtanh-f32",
        "parameterized-leaky-relu-f32", "parameterized-threshold-f32")
}
SUPPLEMENTS = {
    "parameterized-leaky-broadcast-phase": 216,
    "strided-view-grad-accumulation": 582,
    "half-view-owner-geometry": 140,
}


def need(value, message):
    if not value:
        raise ValueError("hosted full33: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def physical(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular input")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                            row.st_mtime_ns, row.st_ctime_ns)
    need(identity(before) == identity(after), "input changed while reading")
    need(expected is None or sha(raw) == expected, "complete input digest: " + str(path))
    return raw


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def save(path, value):
    temporary = path.with_name(path.name + ".pending")
    with temporary.open("xb") as stream:
        stream.write(encoded(value))
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def load(path, role, expected):
    raw = physical(path, expected)
    spec = importlib.util.spec_from_file_location(role, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def clean(receipt):
    return (receipt.get("started") is True and type(receipt.get("exit_code")) is int
            and receipt["exit_code"] == 0 and receipt.get("stdout_EOF") is True
            and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes") == 0
            and not receipt.get("timed_out") and not receipt.get("forced_cleanup")
            and not receipt.get("execution_error") and not receipt.get("cleanup_errors")
            and not receipt.get("running_descendants_after_cleanup"))


class Execution:
    def __init__(self, output):
        self.output = output
        self.output.mkdir(parents=True, exist_ok=False)
        (self.output / "stages").mkdir()
        self.supervisor = load(ROOT / "tests/current_runtime_process.py",
                               "full33_original_supervisor", SUPERVISOR)
        self.report = dict(
            schema="heptatorch.successor-extensions.hosted.v1", status="RUNNING",
            functions=1009, objects=21, source_sha256=SOURCE, native_sha256=IMAGE,
            stages=[], actual_complete33_qualified=False, canonical_credit=False,
            historical_numerical_qualification_transferred=False,
            full_pytorch_rewrite_complete=False)
        self.save()

    def save(self):
        save(self.output / "report.json", self.report)

    def stage(self, name, command, timeout):
        directory = self.output / "stages" / name
        directory.mkdir()
        self.report["phase"] = name
        self.save()
        print(json.dumps(dict(stage=name, status="RUNNING")), flush=True)
        try:
            receipt = self.supervisor.execute([str(item) for item in command],
                directory, timeout, cwd=ROOT, mirror_stderr=False)
        finally:
            path = directory / "runner.json"
            if path.is_file():
                raw = physical(path)
                self.report["stages"].append(dict(name=name, receipt_path=str(path),
                    receipt_sha256=sha(raw), receipt=json.loads(raw)))
                self.save()
        need(clean(receipt), "stage did not finish cleanly: " + name)
        return receipt


def project_parent(args):
    output = args.output.resolve()
    need(not output.is_relative_to(ROOT), "projection output outside the source checkout")
    parent = load(RUNTIME / "canonical1007_activations/project.py",
                  "full33_fresh1007_projection", PARENT_PROJECT)
    fixed = parent.read(args.fixed858_source.resolve(strict=True), parent.FIXED858)
    source = parent.project(fixed)
    proof = parent.verify_complete(fixed, source)
    need(len(parent.bodies(source)) == 1007
         and proof["complete_source_inverse_chain_verified"] is True,
         "complete freshly projected1007 source")
    output.mkdir(parents=True, exist_ok=False)
    (output / "aggregate.hepta").write_bytes(source)
    save(output / "projection.json", proof)
    need(parent.read(args.fixed858_source.resolve(strict=True), parent.FIXED858) == fixed,
         "fixed858 input unchanged")
    print(json.dumps(dict(status="SOURCE_CHECKED_NATIVE_NOT_RUN",
                          functions=1007, source_sha256=sha(source))), flush=True)


def verify_complete(report):
    need(report.get("status") == "SCOPED_PASS"
         and report.get("phase") == "complete"
         and report.get("full_candidate_qualified") is True
         and report.get("functions") == 1009 and report.get("units") == 21
         and report.get("source_sha256") == SOURCE and report.get("native_sha256") == IMAGE
         and report.get("all_suites_same_image") is True
         and report.get("all_additional_qualifications_same_image") is True
         and report.get("two_cold_builds_identical") is True
         and report.get("inputs_unchanged") is True
         and report.get("canonical_credit") is False
         and report.get("full_pytorch_rewrite_complete") is False,
         "complete original full33 result on the actual1009 image")
    suites = report.get("suites", [])
    need(len(suites) == len({row["suite"] for row in suites}) == 33
         and {row["suite"]: row["status"] for row in suites} == SUITE_STATUSES
         and all(row["source_sha256"] == SOURCE and row["native_sha256"] == IMAGE
                 for row in suites),
         "all33 distinct complete numerical matrices")
    supplements = report.get("additional_qualifications", [])
    need(len(supplements) == len(SUPPLEMENTS)
         and {row["name"]: row["cases"] for row in supplements} == SUPPLEMENTS
         and all(row["source_sha256"] == SOURCE and row["native_sha256"] == IMAGE
                 for row in supplements),
         "complete216/582/140 supplementary matrices")
    threshold = [row for row in suites if row["suite"] == "parameterized-threshold-f32"]
    need(len(threshold) == 1 and threshold[0]["cases"] == 9680
         and threshold[0]["backward_cases"] == 6952
         and threshold[0]["runtime_controls"] == 158,
         "all original Threshold numerical/backward/control denominators")
    need(isinstance(report.get("threshold_physical_tail_readback_sha256"), str)
         and len(report["threshold_physical_tail_readback_sha256"]) == 64
         and set(report["threshold_physical_tail_readback_sha256"]) <= set("0123456789abcdef"),
         "the completed physical Threshold tail reader")


def run(args):
    output = args.output.resolve()
    need(not output.is_relative_to(ROOT), "execution output outside the source checkout")
    execution = Execution(output)
    reserve = output / "failure-reserve.bin"
    with reserve.open("xb") as stream:
        stream.write(b" " * (1 << 20))
        stream.flush()
        os.fsync(stream.fileno())
    try:
        need(sys.version_info[:2] == (3, 12), "the pinned CPython3.12 coordinator")
        need(not (HERE / "target.json").exists(), "fresh checkout with no prior physical target")
        prepared = args.prepared_runtime.resolve(strict=True)
        fixed = prepared / "candidate/aggregate.hepta"
        compiler = prepared / "inputs/stack-module-compiler"
        linker = prepared / "inputs/generator-session-linker"
        inputs = {str(path): sha(physical(path)) for path in
            (Path(__file__).resolve(), ROOT / "tests/current_runtime_process.py",
             HERE / "configure.py", HERE / "source_controls.py",
             HERE / "restore_wrappers.py", HERE / "ci.py",
             RUNTIME / "canonical1009_activations/project.py",
             RUNTIME / "canonical1009_activations/source-contract.json",
             RUNTIME / "canonical1009_activations/build_pair.py",
             RUNTIME / "successor_admission/profile.py",
             fixed, compiler, linker, args.install_report.resolve(strict=True))}
        execution.report["entry_inputs"] = inputs
        execution.save()
        core = [sys.executable, "-I", "-S", "-B"]
        interpreter_check = (
            "import json, sys; "
            "assert sys.version_info[:2] == (3, 12); "
            "assert sys.flags.isolated and sys.flags.dont_write_bytecode "
            "and not sys.flags.optimize; "
            "print(json.dumps(dict(version=sys.version, executable=sys.executable)))")
        for index, interpreter in enumerate(dict.fromkeys((args.oracle_python.absolute(),
                                                           args.strict_oracle_python.absolute()))):
            execution.stage("oracle-cpython312-" + str(index),
                [interpreter, "-I", "-B", "-c", interpreter_check], 60)
        execution.stage("restore-source-wrappers", [*core, HERE / "restore_wrappers.py"], 1800)
        parent = output / "parent1007"
        execution.stage("project-complete1007",
            [*core, Path(__file__).resolve(), "project-parent",
             "--fixed858-source", fixed, "--output", parent], 7200)
        pair = output / "configuration-builds"
        execution.stage("two-fresh-configuration-builds",
            [*core, RUNTIME / "canonical1009_activations/build_pair.py",
             "--parent-source", parent / "aggregate.hepta", "--fixed858-source", fixed,
             "--compiler", compiler, "--linker", linker, "--output", pair], 7200)
        first, second = [pair / label for label in ("native-1", "native-2")]
        configuration = output / "configuration"
        execution.stage("configure-actual1009",
            [*core, HERE / "configure.py", "--first", first, "--second", second,
             "--expected-first-build-sha256", sha(physical(first / "build.json")),
             "--expected-second-build-sha256", sha(physical(second / "build.json")),
             "--expected-source-project-sha256", inputs[str(RUNTIME / "canonical1009_activations/project.py")],
             "--expected-source-contract-sha256", inputs[str(RUNTIME / "canonical1009_activations/source-contract.json")],
             "--expected-profile-reader-sha256", PROFILE_READER,
             "--output", configuration], 7200)
        target_raw = physical(HERE / "target.json")
        (configuration / "target.json").write_bytes(target_raw)
        inputs[str(HERE / "target.json")] = sha(target_raw)
        execution.stage("all-original-and-current-source-controls",
            [*core, HERE / "source_controls.py", "--parent-source", fixed,
             "--output", output / "source-controls.json"], 14400)
        controls = json.loads(physical(output / "source-controls.json"))
        need(controls["status"] == "PASS_SOURCE_CONTROLS_ONLY"
             and controls["functions"] == 1009 and controls["objects"] == 21
             and controls["source_sha256"] == SOURCE
             and controls["original32_and_threshold454_source_controls_preserved"] is True,
             "the complete original33 source-control gate")
        numerical = output / "complete33"
        execution.stage("complete-original33-native-matrices",
            [*core, HERE / "ci.py", "--prepared-runtime", prepared,
             "--oracle-python", args.oracle_python.absolute(),
             "--strict-oracle-python", args.strict_oracle_python.absolute(),
             "--oracle-lock", args.oracle_lock.absolute(),
             "--install-report", args.install_report.absolute(),
             "--output", numerical, "--jobs", args.jobs], 43200)
        raw = physical(numerical / "run.json")
        verify_complete(json.loads(raw))
        for spelling, digest in inputs.items():
            physical(Path(spelling), digest)
        execution.report.update(status="PASS_ACTUAL1009_COMPLETE33", phase="complete",
            actual_complete33_qualified=True, complete33_report_sha256=sha(raw),
            configuration_target_sha256=sha(target_raw),
            source_controls_sha256=sha(physical(output / "source-controls.json")),
            all_entry_inputs_unchanged=True)
        execution.save()
        reserve.unlink()
        print(json.dumps(dict(status=execution.report["status"], functions=1009,
                              objects=21, matrices=33, canonical_credit=False)), flush=True)
        return 0
    except BaseException:
        failure = dict(status="FAIL_HOSTED_FULL33", phase=execution.report.get("phase"),
                       traceback=traceback.format_exc(), actual_complete33_qualified=False)
        raw = encoded(failure)
        need(len(raw) <= 1 << 20, "complete failure fits reserved capacity")
        with reserve.open("r+b") as stream:
            stream.write(raw)
            stream.truncate(len(raw))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(reserve, output / "failure.json")
        execution.report.update(failure)
        try:
            execution.save()
        except OSError:
            pass
        print(json.dumps(dict(status="FAIL_HOSTED_FULL33", failure=str(output / "failure.json"))),
              file=sys.stderr, flush=True)
        return 1


def main():
    need(sys.version_info[:2] == (3, 12), "the pinned CPython3.12 coordinator")
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "run with isolated, unoptimized -I -S -B Python")
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    projection = subparsers.add_parser("project-parent")
    projection.add_argument("--fixed858-source", type=Path, required=True)
    projection.add_argument("--output", type=Path, required=True)
    runner = subparsers.add_parser("run")
    for name in ("prepared-runtime", "oracle-python", "strict-oracle-python",
                 "oracle-lock", "install-report", "output"):
        runner.add_argument("--" + name, type=Path, required=True)
    runner.add_argument("--jobs", choices=(1, 2), type=int, default=1)
    args = parser.parse_args()

    def interrupted(number, _frame):
        raise InterruptedError("hosted full33 received signal " + str(number))
    for number in (signal.SIGINT, signal.SIGTERM):
        signal.signal(number, interrupted)
    if args.command == "project-parent":
        project_parent(args)
        return 0
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
