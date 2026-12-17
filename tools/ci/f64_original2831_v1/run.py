#!/usr/bin/env python3
"""Consume the real original33 build, then execute the complete original F64 chain."""
import argparse
import ast
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = Path("/home/runner/work/_temp/original33-actual-50133186540-1")
EXTERNAL = Path("/home/runner/work/HeptaTorch/HeptaTorch/producer")
TOOLCHAIN = Path("/opt/hostedtoolcache/Python/3.12.16/x64/bin/python3.12")
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
NATIVE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
WHEEL = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
ARCHIVE = "25eb643790375d4a5285fc247fdc623727e40658bf0d59a44a5f86f28afe420c"
ADMISSION = "tools/current_runtime/successor_admission/"
SUCCESSOR = "tools/current_runtime/successor_image16_v1/"
WATCHPOINT = "tools/current_runtime/family_word_watchpoint_v5_v1/"
WATCH_PROFILE = "reports/family_watchpoint2831_v1/actual2831-v4/profile.json"
RESTORER = "reports/original33_image16_v1/hosted50133186540/complete-artifact-readback-v1/read_complete_originals.py"
FLOOR = 20 * (1 << 30)
RESERVE = 2 * (1 << 30)


def need(ok, message):
    if not ok:
        raise ValueError("complete original F64 hosted chain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def save(path, value):
    path.write_bytes(encoded(value))


def physical(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "independent regular file: " + str(path))
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, name) == getattr(after, name) for name in fields),
         "complete file remains physically unchanged")
    return dict(bytes=after.st_size, sha256=digest, mode=stat.S_IMODE(after.st_mode),
                physical={name: getattr(after, name) for name in fields})


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        row = physical(path)
        if isinstance(expected, str):
            need(row["sha256"] == expected, "complete fixed SHA: " + str(path))
        elif expected is not None:
            need(all(row[k] == expected[k] for k in ("bytes", "sha256", "mode")),
                 "complete fixed bytes, SHA and mode: " + str(path))
        need(str(path) not in self.records or self.records[str(path)] == row,
             "every previously bound input remains physically unchanged")
        raw = path.read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"]
             and all(getattr(path.lstat(), k) == v for k, v in row["physical"].items()),
             "complete returned bytes have the same physical identity")
        if isinstance(expected, dict) and "git_sha1" in expected:
            need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                 == expected["git_sha1"], "complete original Git blob")
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, row in self.records.items():
            need(physical(Path(path)) == row, "all bound inputs survive the complete execution")


def load(path, inputs, name, expected=None):
    raw = inputs.bind(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def write(path, raw, mode=0o644):
    need(path.is_absolute() and path.resolve() == path, "canonical destination before any creation")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)
    need(path.read_bytes() == raw and physical(path)["mode"] == mode,
         "entire independent saved source and mode")


def source_inputs(repository, output, inputs):
    lock = json.loads(inputs.bind(HERE / "inputs.json"))
    need(lock["schema"] == "heptatorch.original-F64.hosted.fixed-inputs.v1"
         and lock["source_sha256"] == SOURCE and lock["native_sha256"] == NATIVE
         and lock["original_source_gates"] == 33 and lock["mandatory_F64_cases"] == 1124
         and lock["mandatory_F64_sessions"] == 1175
         and lock["full_original35_groups"] == 35 and lock["full_original35_cases"] == 16365
         and lock["original_floor_bytes"] == FLOOR and lock["separate_reserve_bytes"] == RESERVE,
         "unchanged full original denominators and resource floor")
    files = {}
    for relative, expected in sorted(lock["files"].items()):
        raw = inputs.bind(repository / relative, expected)
        if relative.endswith(".py"):
            ast.parse(raw, filename=relative)
        write(output / "controller-inputs" / relative, raw, expected["mode"])
        files[relative] = expected
    for path in (Path(__file__).resolve(), HERE / "inputs.json", HERE / "download_original.py",
                 HERE / "consume_public192.py", HERE / "preserve.py",
                 repository / ".github/workflows/hia-f64-original2831.yml"):
        raw = inputs.bind(path)
        relative = path.relative_to(repository)
        target = output / "controller-inputs" / relative
        if not target.exists():
            write(target, raw, stat.S_IMODE(path.stat().st_mode))
    save(output / "complete-controller-inputs.json", inputs.records)
    return lock


def resources(output):
    cpu = Path("/proc/cpuinfo").read_bytes()
    row = dict(platform=sys.platform, machine=platform.machine(), implementation=sys.implementation.name,
        python=list(sys.version_info[:3]), available_output_bytes=shutil.disk_usage(output).free,
        original_floor_bytes=FLOOR, separate_reserve_bytes=RESERVE,
        cpuinfo_sha256=sha(cpu), avx2=b" avx2 " in b" " + cpu.replace(b"\n", b" ") + b" ")
    need(row["platform"] == "linux" and row["machine"] == "x86_64" and row["implementation"] == "cpython"
         and row["python"] == [3, 12, 16] and row["avx2"], "fixed original hosted CPython and x86_64 AVX2")
    need(Path(sys.executable).resolve(strict=True) == TOOLCHAIN, "the original physical hosted Python path")
    need(row["available_output_bytes"] >= FLOOR + RESERVE, "the original20 GiB floor and separate2 GiB reserve")
    return row


def complete(receipt):
    return (isinstance(receipt, dict) and receipt.get("started") is True
        and type(receipt.get("exit_code")) is int and receipt["exit_code"] == 0
        and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
        and receipt.get("stderr_bytes") == 0 and not receipt.get("timed_out")
        and not receipt.get("forced_cleanup") and not receipt.get("execution_error")
        and not receipt.get("error") and not receipt.get("cleanup_errors")
        and not receipt.get("running_descendants_after_cleanup"))


def stage(supervisor, output, report, name, argv, timeout, cwd):
    directory = output / "stages" / name
    directory.mkdir(parents=True)
    request = dict(argv=argv, cwd=str(cwd), timeout_seconds=timeout)
    save(directory / "request.json", request)
    row = dict(name=name, request=request, receipt=None)
    report["stages"].append(row)
    save(output / "report.json", report)
    print(json.dumps(dict(stage=name, state="starting")), flush=True)
    receipt = None
    try:
        receipt = supervisor.execute(argv, directory, timeout, cwd=cwd, mirror_stderr=False)
    finally:
        if receipt is None:
            try:
                receipt = json.loads((directory / "runner.json").read_bytes())
            except (OSError, ValueError):
                pass
        row["receipt"] = receipt
        save(output / "report.json", report)
    need(complete(receipt), "complete unchanged-supervisor stage: " + name)
    need(json.loads((directory / "runner.json").read_bytes()) == receipt, "complete original receipt")
    for channel in ("stdout", "stderr"):
        raw = (directory / ("runner." + channel)).read_bytes()
        need(len(raw) == receipt[channel + "_bytes"] and sha(raw) == receipt[channel + "_sha256"],
             "every complete original process stream")
    print(json.dumps(dict(stage=name, state="completed", exit_code=receipt["exit_code"])), flush=True)
    return receipt


def restore_external(inputs, output):
    mapping = json.loads(inputs.bind(ORIGINAL / "complete-external-input-copies.json"))
    need(len(mapping) == 69 and not EXTERNAL.exists(), "the entire original69 external input population and new producer root")
    result = {}
    for name, row in sorted(mapping.items()):
        target = Path(name)
        expected = row["original_physical_identity"]
        source = ORIGINAL / row["copy"]
        need(source.resolve(strict=True).is_relative_to(ORIGINAL / "external-input-copies"),
             "original archived external copy remains confined")
        raw = inputs.bind(source, expected)
        if target == TOOLCHAIN:
            need(inputs.bind(target, expected) == raw, "existing fixed system Python is read, never overwritten")
        else:
            need(target.is_absolute() and target.resolve() == target and target.is_relative_to(EXTERNAL),
                 "only canonical original producer files may be freshly restored")
            write(target, raw, expected["mode"])
            need(inputs.bind(target, expected) == raw, "whole restored external file")
        result[name] = dict(original_record=expected, fresh_physical_identity=inputs.records[name],
                            old_physical_identity_transferred=False)
    need(sum(Path(name).is_relative_to(EXTERNAL) for name in result) == 68,
         "exact68 fresh producer files and one existing original Python")
    save(output / "complete-external-input-restoration.json", result)


def reference_source(repository, candidate, output, lock, inputs):
    root = output / "reference-source"
    root.mkdir()
    for relative in ("compatibility/pytorch-oracle-lock.json", "compatibility/upstream-lock.json",
                     "compatibility/pytorch-reference-requirements.txt",
                     "compatibility/pytorch-official-wheel-members.json", "tests/pinned_reference_custody.py",
                     "tests/current_runtime_process.py"):
        path = candidate / relative
        raw = inputs.bind(path)
        write(root / relative, raw, stat.S_IMODE(path.stat().st_mode))
    for relative in ("tools/strict_private_reference_v1/dependencies.py",
                     "artifacts/current_runtime/typed_leaf_hole2894_v1/python3.12.xz"):
        expected = lock["files"][relative]
        write(root / relative, inputs.bind(repository / relative, expected), expected["mode"])
    return root


def validate_gate(value):
    need(value["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(value["stages"]) == 33
         and all(r["status"] == "PASS_SOURCE_ADMISSION_ONLY" for r in value["stages"])
         and value["failures"] == [] and value["source_sha256"] == SOURCE and value["native_sha256"] == NATIVE
         and value["original_group_count"] == 35 and value["original_case_count"] == 16365
         and value["mandatory_f64_cases"] == 1124 and value["mandatory_f64_sessions"] == 1175,
         "all original33 source predicates and the whole35/F64 domain")


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original assertion-enabled Python -I -S -B")
    repository = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.is_relative_to(repository), "independent physical result root")
    if args.check_inputs:
        need(not output.exists(), "fresh source-only input result")
        output.mkdir(parents=True)
    else:
        need(output.is_dir() and {p.name for p in output.iterdir()} == {"input-download"},
             "only the completed original artifact download precedes this new execution")
    inputs = Inputs()
    report = dict(schema="heptatorch.original-F64.complete-hosted-chain.v1", status="RUNNING", stages=[],
        source_sha256=SOURCE, native_sha256=NATIVE, original_source_gates=33, cases=1124, native_sessions=1175,
        check_inputs_only=args.check_inputs, native_application_executed=False, actual_Torch_import_executed=False,
        F64_qualified=False, full_original35_qualified=False, full_pytorch_rewrite_complete=False,
        cold_builds_rerun=0, historical_physical_identity_transferred=False, historical_numerical_qualification_transferred=False,
        github_commit=os.environ.get("GITHUB_SHA"), github_run_id=os.environ.get("GITHUB_RUN_ID"),
        github_run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"))
    error = None
    try:
        lock = source_inputs(repository, output, inputs)
        if args.check_inputs:
            inputs.recheck()
            report.update(status="PASS_COMPLETE_F64_CONTROLLER_INPUTS_SOURCE_ONLY", all_inputs_unchanged=True)
        else:
            report["resources_before_restore"] = resources(output)
            download = json.loads(inputs.bind(output / "input-download/report.json"))
            need(download["status"] == "PASS_EXACT_COMPLETED_ORIGINAL33_ARTIFACT_DOWNLOAD"
                 and download["artifact_id"] == 17156012152 and download["bytes"] == 431847313
                 and download["sha256"] == ARCHIVE, "complete original source33 artifact download")
            restorer = load(repository / RESTORER, inputs, "F64_complete_fixed_original33_artifact_reader")
            restoration = restorer.read_all(output / "input-download/original33-complete-originals.zip",
                output / "whole-original33-restoration", restore=True)
            need(restoration["status"] == "PASS_ALL_3463_ORIGINAL_MEMBERS"
                 and restoration["fresh_absolute_path_restore"] is True and restoration["restored_files"] == 2954,
                 "every original archived file and exact mode physically restored")
            restore_external(inputs, output)
            candidate = ORIGINAL / "source33/candidate"
            prepared = ORIGINAL / "source33"
            validate_gate(json.loads(inputs.bind(ORIGINAL / "source33/original33/report.json")))
            additions = {}
            for relative in lock["candidate_original_additions"]:
                expected = lock["files"][relative]
                raw = inputs.bind(repository / relative, expected)
                target = candidate / relative
                existed = target.exists()
                if existed:
                    need(inputs.bind(target, expected) == raw, "existing original addition is already byte exact")
                else:
                    write(target, raw, expected["mode"])
                additions[relative] = dict(**expected, already_present=existed)
            save(output / "candidate-original-additions.json", additions)
            supervisor = load(candidate / "tests/current_runtime_process.py", inputs,
                "F64_unchanged_original_outer_supervisor", lock["original_supervisor_sha256"])
            flags = [sys.executable, "-I", "-S", "-B"]
            capture = output / "session-identities"
            config = candidate / ADMISSION / "run-config.json"
            need(physical(config)["sha256"] == lock["original_candidate_config_sha256"], "whole original candidate configuration")
            stage(supervisor, output, report, "01-F64-session-source-observation", [*flags,
                str(repository / SUCCESSOR / "prepare_f64_process_identity.py"), "--candidate", str(candidate),
                "--capture-root", str(capture), "--output", str(output / "session-source-preparation"),
                "--expected-config-sha256", lock["original_candidate_config_sha256"]], 900, repository)
            adapter = json.loads(inputs.bind(output / "session-source-preparation/report.json"))
            need(adapter["status"] == "PREPARED_COMPLETE_F64_SESSION_IDENTITY_SOURCE_ONLY"
                 and adapter["every_original_byte_and_mode_rechecked"] is True
                 and adapter["native_executed"] is False and adapter["Torch_executed"] is False,
                 "complete reversible Session observation; no execution credit")
            source_gate = output / "source33-after-session-observation"
            stage(supervisor, output, report, "02-all-original33-after-observation", [*flags,
                str(candidate / ADMISSION / "preflight_original.py"), "--output", str(source_gate)], 7200, candidate)
            gate_path = source_gate / "report.json"
            gate_raw = inputs.bind(gate_path)
            validate_gate(json.loads(gate_raw))
            stage(supervisor, output, report, "03-complete-public192-context", [*flags,
                str(HERE / "consume_public192.py"), "--candidate", str(candidate), "--context",
                str(EXTERNAL / SUCCESSOR / "public192_context.py"), "--physical-inputs",
                str(repository / ADMISSION / "profile.py"), "--output", str(output / "complete-public192-context.json.gz")],
                1800, candidate)
            source = reference_source(repository, candidate, output, lock, inputs)
            report["actual_Torch_import_executed"] = None
            stage(supervisor, output, report, "04-fresh-fixed-reference-environment", [*flags,
                str(repository / "tools/ci/fixed_python312_reference_v1/environment.py"), "--repository", str(source),
                "--prefix", str(output / "reference-prefix"), "--output", str(output / "reference-environment")], 7500, repository)
            environment_raw = inputs.bind(output / "reference-environment/report.json")
            environment = json.loads(environment_raw)
            bootstrap_path = output / "reference-environment-bootstrap-admission/report.json"
            bootstrap_raw = inputs.bind(bootstrap_path)
            bootstrap = json.loads(bootstrap_raw)
            need(bootstrap["schema"] == "heptatorch.fixed-python312.system-base.v1"
                 and bootstrap["status"] == "PASS_FRESH_FIXED_REFERENCE_FROM_SYSTEM_BASE_AND_INHERITED_IMPORT"
                 and bootstrap["actual_ctypes_import_executed"] is True
                 and bootstrap["actual_Torch_import_executed"] is True
                 and bootstrap["actual_original_installation_processes"] == 7
                 and bootstrap["all_inputs_unchanged"] is True
                 and bootstrap["original_controller_executable_unchanged"] is True
                 and bootstrap["original_environment_source_unchanged"] is True
                 and bootstrap["numerical_population_qualified"] is False
                 and bootstrap["native_HIA_executed"] is False
                 and bootstrap["preflight_only"] is False
                 and bootstrap["original_report"] == dict(
                     path=str(output / "reference-environment/report.json"),
                     bytes=len(environment_raw), sha256=sha(environment_raw)),
                 "complete compatible fixed Python bootstrap and unchanged original installer report")
            report["reference_bootstrap_admission"] = dict(path=str(bootstrap_path),
                bytes=len(bootstrap_raw), sha256=sha(bootstrap_raw), status=bootstrap["status"])
            need(environment["status"] == "PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT"
                 and environment["actual_Torch_import_executed"] is True
                 and environment["python_identity"] == lock["reference_python"]
                 and environment["wheel_identity"] == dict(bytes=209530490, sha256=WHEEL),
                 "complete fresh exact interpreter and wheel installation")
            report["actual_Torch_import_executed"] = True
            python = Path(environment["python"])
            wheel = Path(environment["wheel"])
            wheel_raw = inputs.bind(wheel, WHEEL)
            write(source / "build/pytorch-reference-wheel.whl", wheel_raw)
            del wheel_raw
            actual_install = inputs.bind(output / "reference-environment/install.json")
            installs = json.loads(actual_install)["install"]
            oracle = json.loads(inputs.bind(source / "compatibility/pytorch-oracle-lock.json"))["oracle"]
            for package, version in (("torch", oracle["version"]), ("numpy", "2.3.5")):
                rows = [r for r in installs if r["metadata"]["name"].lower() == package]
                need(len(rows) == 1 and rows[0]["requested"] is True and rows[0]["metadata"]["version"] == version,
                     "one original requested installed package: " + package)
            for name in ("pytorch-install.json", "pytorch-reference-support-install.json"):
                write(source / "build" / name, actual_install)
            oracle_lock = output / "reference-oracle.lock"
            stage(supervisor, output, report, "05-independent-original-reference-snapshots", [*flags,
                str(repository / ADMISSION / "prepare_reference_independent.py"), "--source-repository", str(source),
                "--candidate", str(candidate), "--torch-python", str(python), "--oracle-lock", str(oracle_lock),
                "--output", str(output / "reference-preparation")], 2100, repository)
            reference = json.loads(inputs.bind(output / "reference-preparation/report.json"))
            need(reference["status"] == "PASS_PREPARED_INDEPENDENT_ORIGINAL_REFERENCE_SNAPSHOTS"
                 and reference["actual_preparation_processes"] == reference["successful_preparation_processes"] == 2
                 and reference["installed_members_per_copy"] == 12567
                 and reference["installed_bytes_per_copy"] == 751277549
                 and reference["all_snapshot_link_counts_one"] is True and reference["all_snapshot_inodes_distinct"] is True,
                 "both entire independently stored original snapshots and both real preparation processes")
            capture.mkdir()
            f64 = output / "original-F64"
            trace = output / "family-trace"
            monitor = EXTERNAL / WATCHPOINT / "watchpoint.py"
            consumer = EXTERNAL / WATCHPOINT / "family_observation.py"
            watch_profile = EXTERNAL / WATCH_PROFILE
            original_argv = [*flags, str(repository / ADMISSION / "run_f64.py"), "--prepared", str(prepared),
                "--source-gate", str(gate_path), "--expected-source-gate-sha256", sha(gate_raw),
                "--torch-python", str(python), "--oracle-lock", str(oracle_lock), "--output", str(f64)]
            need(len(original_argv) == 17, "all original F64 arguments")
            save(output / "original-F64-argv.json", original_argv)
            observed_argv = [*flags, str(monitor), "--profile", str(watch_profile), "--output", str(trace),
                             "--", *original_argv]
            save(output / "execution-intent.json", dict(original_argv=original_argv, original_root_cwd=None,
                observer_argv=observed_argv, candidate=str(candidate), source_gate_sha256=sha(gate_raw),
                native_sha256=NATIVE, capture_root=str(capture), original_stage_timeouts=[600, 3600, 3600],
                original_coordinator_unchanged=True, observer_started_before_every_native_child=True))
            report["resources_before_F64"] = resources(output)
            report["native_application_executed"] = None
            report["F64_execution_attempt_started"] = True
            stage(supervisor, output, report, "06-original-F64-under-fixed-V5-ancestor", observed_argv, 8100, candidate)
            numerical = json.loads(inputs.bind(f64 / "report.json"))
            need(numerical["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY"
                 and numerical["cases"] == 1124 and numerical["native_sessions"] == 1175
                 and numerical["source_sha256"] == SOURCE and numerical["native_sha256"] == NATIVE,
                 "all original numerical and complete physical F64 predicates")
            report["native_application_executed"] = True
            stage(supervisor, output, report, "07-complete-original-F64-and-independent-family-join", [*flags,
                str(repository / SUCCESSOR / "f64_process_family_binding.py"), "--candidate", str(candidate),
                "--execution-report", str(f64 / "report.json"), "--capture-root", str(capture),
                "--trace-directory", str(trace), "--profile-path", str(watch_profile),
                "--observer-source-path", str(monitor), "--consumer-source-path", str(consumer),
                "--original-argv", str(output / "original-F64-argv.json"),
                "--output", str(output / "complete-F64-family-join.json.gz")], 3600, candidate)
            joined_raw = gzip.decompress(inputs.bind(output / "complete-F64-family-join.json.gz"))
            joined = json.loads(joined_raw)
            need(joined["status"] == "PASS_COMPLETE_F64_ORIGINAL_PHYSICAL_AND1175_FAMILY_PROCESS_JOIN"
                 and joined["cases"] == 1124 and joined["native_sessions"] == 1175,
                 "all original1175 process identities, complete wire and independent fixed V5 trace")
            inputs.recheck()
            report.update(status="PASS_COMPLETE_ORIGINAL_F64_AND1175_INDEPENDENT_FAMILY_JOIN",
                F64_qualified=True, all_inputs_unchanged=True,
                final_join_bytes=len(joined_raw), final_join_sha256=sha(joined_raw),
                original_source_gate_sha256=sha(gate_raw), original_F64_report_sha256=sha(inputs.bind(f64 / "report.json")),
                fresh_environment_uses_its_own_original_install_report=True,
                full_original35_qualification_still_required=True)
    except BaseException:
        error = traceback.format_exc()
        report.update(status="FAIL_COMPLETE_ORIGINAL_F64_HOSTED_ATTEMPT_RETAINED", error=error, F64_qualified=False)
    finally:
        report["inputs"] = inputs.records
        save(output / "report.json", report)
        print(json.dumps({k: report[k] for k in ("status", "F64_qualified", "native_application_executed",
            "actual_Torch_import_executed", "full_original35_qualified", "full_pytorch_rewrite_complete")}), flush=True)
    return 1 if error else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-inputs", action="store_true")
    raise SystemExit(run(parser.parse_args()))
