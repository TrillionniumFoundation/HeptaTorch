#!/usr/bin/env python3
"""Execute the unchanged97 reference and full custody in a declared-only source tree."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import binding as b

WORKFLOW = ".github/workflows/hia-common2699-signbit97-successor.yml"
PROCESS_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
STATIC_RUNTIME = ("build/pytorch-reference-wheel.whl", "build/pytorch-install.json",
                  "build/pytorch-reference-support-install.json")


def identity(path):
    path = Path(path); before = path.lstat()
    b.need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "one whole ordinary closure input")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    b.need(all(getattr(before, n) == getattr(after, n) for n in fields), "stable whole closure input")
    return dict(bytes=after.st_size, sha256=digest, mode=stat.S_IMODE(after.st_mode))


def files(root):
    rows = {}
    for path in sorted(root.rglob("*")):
        b.need(not path.is_symlink(), "no hidden linked source or runtime input")
        if path.is_file():
            rows[path.relative_to(root).as_posix()] = identity(path)
        else:
            b.need(path.is_dir(), "ordinary closure tree")
    return rows


class EntryAudit:
    def __init__(self, manifest_path):
        self.record = json.loads(b.read(manifest_path))
        b.need(self.record["schema"] == "heptatorch.signbit97.actual-reference.declared-inputs.v1"
               and self.record["repository"] == str(ROOT.resolve()), "actual declared-only repository")
        self.before = files(ROOT)
        b.need(self.before == self.record["files"], "no extra source/runtime file can satisfy the original collector")
        self.reads = set()
        self.requests = []
        self.active = False

    def activate(self):
        b.need(not self.active, "one actual entry audit")
        self.active = True
        sys.addaudithook(self.audit)

    def audit(self, event, arguments):
        if not self.active:
            return
        if event == "subprocess.Popen":
            executable, argv, cwd, environment = arguments
            expected = self.record["reference_argv"]
            b.need(list(map(str, argv)) == expected and str(cwd) == str(ROOT.resolve())
                   and environment == {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
                   and not self.requests, "the only launched child is the exact original reference")
            self.requests.append(dict(event=event, argv=list(map(str, argv)), cwd=str(cwd), environment=environment))
        elif event in ("os.exec", "os.posix_spawn", "os.system"):
            raise ValueError("reference closure cannot launch another executable")
        elif event == "open" and arguments and isinstance(arguments[0], (str, bytes, os.PathLike)):
            path = Path(os.fsdecode(arguments[0])).absolute()
            if not path.is_relative_to(ROOT):
                return
            name = path.relative_to(ROOT).as_posix()
            if "__pycache__" in path.parts and path.suffix == ".pyc" and not path.exists():
                return
            b.need(name in self.before, "actual repository read absent from the complete declared input set: " + name)
            mode = arguments[1] if len(arguments) > 1 else None
            flags = arguments[2] if len(arguments) > 2 else 0
            b.need(not (isinstance(mode, str) and any(c in mode for c in "wax+"))
                   and not (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)),
                   "no write to any frozen source/runtime input")
            self.reads.add(name)

    def complete(self, report, fixed, inputs, output):
        inputs.recheck()
        b.need(len(self.requests) == 1 and report["native_executed"] is False
               and report["compiler_executed"] is False and report["Torch_executed"] is True
               and report["full_installation_provenance_verified"] is True,
               "one complete actual strict reference with no native or compiler execution")
        original = json.loads(b.read(Path(fixed["root"]) / "report.json"))
        b.need(original["status"] == "OBSERVED_SIGNBIT" and original["cases"] == 97
               and len(original["rows"]) == 97 and original["inputs_unchanged"] is True,
               "all97 actual original Torch observations completed")
        after = files(ROOT)
        b.need(after == self.before, "all declared source/runtime bytes and modes unchanged, no extra files")
        self.active = False
        result = dict(schema="heptatorch.signbit97.actual-reference.custody-closure.v1",
            status="PASS_COMPLETE_ORIGINAL97_REFERENCE_AND_ACTUAL_CUSTODY_CLOSURE",
            reference_cases=97, native_executed=False, compiler_executed=False, Torch_executed=True,
            complete_original_reference_modified=False, complete_original_reference_custody=fixed["custody"],
            reference_sha256=fixed["report_sha256"], complete_original_inputs=inputs.records,
            actual_repository_reads=sorted(self.reads), launched_children=self.requests,
            declared_files=self.before, all_declared_files_unchanged=True,
            no_undeclared_repository_files=True, native_qualification_granted=False)
        b.dump(output / "reference-custody-closure.json", result)
        print(json.dumps({k: result[k] for k in ("status", "reference_cases", "native_executed", "Torch_executed")}),
              flush=True)


def guard(path):
    memory = int(next(row.split()[1] for row in Path("/proc/meminfo").read_text().splitlines()
                      if row.startswith("MemAvailable:"))) * 1024
    free = shutil.disk_usage(path).free
    b.need(free >= 2 << 30 and memory >= 2 << 30,
           "reference-only closure keeps2GiB physical disk and memory headroom")
    return dict(disk_free_bytes=free, memory_available_bytes=memory)


def link_complete(source, target, expected):
    b.need(identity(source) == expected, "whole original input before isolated restoration")
    target.parent.mkdir(parents=True, exist_ok=True)
    b.need(not target.exists(), "new declared-only target")
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)
    b.need(identity(target) == expected == identity(source), "complete isolated bytes/mode and original source retained")


def process_complete(receipt, directory):
    b.need(receipt["started"] is receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
           and receipt["exit_code"] == 0 and receipt["stderr_bytes"] == 0
           and not receipt.get("timed_out") and not receipt.get("forced_cleanup")
           and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == []
           and receipt["terminated_process_groups"] == [], "whole reference-only child termination")
    for channel in ("stdout", "stderr"):
        raw = b.read(directory / ("runner." + channel))
        b.need(len(raw) == receipt[channel + "_bytes"] and b.sha(raw) == receipt[channel + "_sha256"],
               "complete actual reference-only stream")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("build-report", "base-build-report", "common-build-report", "donor-parent-source", "torch-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--bound-source-root", type=Path)
    args = parser.parse_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "all original assertions under Python-I-S-B")
    out = args.output.resolve(); out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.signbit97.declared-only-custody-execution.v1",
                  status="FAIL", native_executed=False, compiler_executed=False, outputs_deleted=False)
    processes = []
    try:
        report["initial_resources"] = guard(out)
        paths = json.loads(b.read(ROOT / WORKFLOW))["on"]["push"]["paths"]
        b.need(len(paths) == len(set(paths)) and all(not any(c in n for c in "*?[") for n in paths),
               "literal complete actual workflow source population")
        sources = {name: identity(ROOT / name) for name in sorted(paths)}
        runtime = {name: identity(ROOT / name) for name in STATIC_RUNTIME}
        anchor = json.loads(b.read(ROOT / "compatibility/pytorch-official-wheel-members.json"))
        record_name = anchor["captured_core_members"]["original-wheel-RECORD"]
        members = {name: pin for name, pin in anchor["members"].items()
                   if pin["kind"] == "file" and name != record_name}
        b.need(len(members) == 12567, "all original immutable installed members")
        for name, expected in members.items():
            relative = "build/pytorch-reference-installed/" + name
            actual = identity(ROOT / relative)
            b.need(actual == dict(bytes=expected["bytes"], sha256=expected["sha256"], mode=expected["mode"] & ~0o022),
                   "complete official installed runtime member: " + name)
            runtime[relative] = actual
        admitted = dict(sources, **runtime)
        isolated = out / "source/HeptaTorch"; isolated.mkdir(parents=True)
        for name, expected in admitted.items():
            link_complete(ROOT / name, isolated / name, expected)
        b.need(files(isolated) == admitted, "only declared static and exact generated runtime inputs restored")
        native = args.build_report.resolve().parent / "native"
        profile = out / "complete-isolated-profile"
        output = out / "original97-reference"
        torch_python = args.torch_python.absolute()
        reference_argv = [str(torch_python), "-B", str(isolated / "tests/signbit/reference.py"),
                          "--repository", str(isolated), "--output", str(output / "reference")]
        manifest = out / "declared-inputs.json"
        b.dump(manifest, dict(schema="heptatorch.signbit97.actual-reference.declared-inputs.v1",
            repository=str(isolated), source_root=str(ROOT), files=admitted, static_source_files=sorted(sources),
            runtime_input_files=sorted(runtime), reference_argv=reference_argv))
        process_path = ROOT / "tests/current_runtime_process.py"
        b.need(b.sha(b.read(process_path)) == PROCESS_SHA, "entire original process-tree supervisor")
        supervisor = b.s.module(b.read(process_path), process_path, "signbit97_original_closure_supervisor")
        flags = [sys.executable, "-I", "-S", "-B"]
        common = ["--build-report", str(args.build_report.resolve()),
                  "--base-build-report", str(args.base_build_report.resolve()),
                  "--common-build-report", str(args.common_build_report.resolve()),
                  "--donor-parent-source", str(args.donor_parent_source.resolve())]
        bound_root = args.bound_source_root.resolve() if args.bound_source_root else ROOT
        commands = [
            ("complete-isolated-profile", [*flags, str(isolated / "tests/common2699_signbit_successor_v1/profile_check.py"),
                *common, "--bound-source-root", str(bound_root), "--output", str(profile)]),
            ("complete-original-reference-custody", [*flags,
                str(isolated / "tests/common2699_signbit_successor_v1/entry.py"),
                "--context", str(profile / "context.json"), "--profile", "original",
                "--reference-custody-only", "--declared-inputs", str(manifest),
                "--build-directory", str(native), "--expected-build-sha256", b.sha(b.read(native / "build.json")),
                "--torch-python", str(torch_python), "--output", str(output)]),
        ]
        for name, argv in commands:
            guard(out)
            directory = out / "processes" / name; directory.mkdir(parents=True)
            receipt = supervisor.execute(argv, directory, 900, cwd=ROOT)
            b.dump(directory / "process.json", receipt)
            processes.append(dict(name=name, receipt=receipt, directory=str(directory)))
            process_complete(receipt, directory)
        actual = json.loads(b.read(output / "reference-custody-closure.json"))
        b.need(actual["status"] == "PASS_COMPLETE_ORIGINAL97_REFERENCE_AND_ACTUAL_CUSTODY_CLOSURE"
               and actual["reference_cases"] == 97 and actual["native_executed"] is False
               and actual["all_declared_files_unchanged"] is actual["no_undeclared_repository_files"] is True,
               "complete actual reference and original pure custody succeeded")
        b.need(files(isolated) == admitted and all(identity(ROOT / n) == pin for n, pin in admitted.items()),
               "all actual source and exact runtime inputs unchanged at both locations")
        report.update(status="PASS_DECLARED_ONLY_ORIGINAL97_REFERENCE_AND_COMPLETE_CUSTODY",
            Torch_executed=True, reference_cases=97, all_source_and_runtime_inputs_unchanged=True,
            declared_static_files=len(sources), declared_runtime_files=len(runtime),
            actual_reference_custody=dict(path=str(output / "reference-custody-closure.json"),
                **b.identity(b.read(output / "reference-custody-closure.json"))),
            source_manifest=dict(path=str(manifest), **b.identity(b.read(manifest))),
            complete_original_custody=actual["complete_original_reference_custody"],
            explicit_actual_launcher_profile=True, native_qualification_granted=False)
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report["processes"] = processes
        b.dump(out / "report.json", report)
        print(json.dumps({k: report.get(k) for k in ("status", "reference_cases", "native_executed", "error")}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
